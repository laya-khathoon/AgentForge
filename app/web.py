"""A small web UI on top of the same agent core (Phase 6).

Run it with:  uvicorn app.web:app --host 127.0.0.1 --port 8000
or simply:    python -m app.web
Then open http://127.0.0.1:8000 in a browser.

The web chat uses the same tool loop as the terminal. A write tool still
needs approval: the reply asks, and only typing yes as the next message runs
it. Everything stays on the local machine; bind to 127.0.0.1 only.
"""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

from app.agent.planner import run_plan
from app.agent.tool_chat import answer_with_tools
from app.main import DEFAULT_MODEL, MAX_TURNS, SYSTEM_MESSAGE, ChatError, chat
from app.tools.registry import TOOLS, run_tool

MAX_MESSAGE_CHARS = 4000

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AgentForge</title>
<style>
  body { margin:0; font:15px/1.6 system-ui,sans-serif; background:#101418; color:#e8edf2;
         display:flex; flex-direction:column; height:100vh; }
  header { padding:12px 18px; border-bottom:1px solid #232b33; font-weight:600; }
  header small { color:#8b98a5; font-weight:400; margin-left:8px; }
  #log { flex:1; overflow-y:auto; padding:18px; display:flex; flex-direction:column; gap:10px; }
  .msg { max-width:70ch; padding:10px 14px; border-radius:10px; white-space:pre-wrap; }
  .you { align-self:flex-end; background:#1f6feb; color:#fff; }
  .bot { align-self:flex-start; background:#1b232b; border:1px solid #2a3540; }
  .sys { align-self:center; color:#8b98a5; font-size:13px; }
  form { display:flex; gap:10px; padding:12px 18px; border-top:1px solid #232b33; }
  input { flex:1; padding:12px 14px; border-radius:8px; border:1px solid #2a3540;
          background:#0c1014; color:#e8edf2; font-size:15px; }
  button { padding:12px 20px; border-radius:8px; border:0; background:#1f6feb;
           color:#fff; font-weight:600; cursor:pointer; }
</style>
</head>
<body>
<header>AgentForge<small>local chat over Ollama - nothing leaves this machine</small></header>
<div id="log"></div>
<form id="f"><input id="t" autocomplete="off" placeholder="Type a message. Commands: /tools /plan /reset"><button>Send</button></form>
<script>
const log = document.getElementById('log');
function add(text, cls) {
  const d = document.createElement('div');
  d.className = 'msg ' + cls; d.textContent = text;
  log.appendChild(d); log.scrollTop = log.scrollHeight;
}
add('AgentForge web chat. Commands: /tools, /plan <request>, /reset.', 'sys');
document.getElementById('f').addEventListener('submit', async (e) => {
  e.preventDefault();
  const box = document.getElementById('t');
  const text = box.value.trim();
  if (!text) return;
  box.value = '';
  add(text, 'you');
  try {
    const r = await fetch('/api/chat', { method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({message: text}) });
    const data = await r.json();
    add(data.reply || data.error || 'No reply.', 'bot');
  } catch (err) { add('Could not reach the server.', 'sys'); }
});
</script>
</body>
</html>
"""


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)


class PendingApproval(Exception):
    """Raised by the web approve callback; carries the write tool request."""

    def __init__(self, name, argument):
        super().__init__(name)
        self.name = name
        self.argument = argument


def _new_history():
    return [SYSTEM_MESSAGE.copy()]


def create_app(chat_fn=chat, model=DEFAULT_MODEL):
    """Build the web app around one chat session. chat_fn is the model call."""
    app = FastAPI(title="AgentForge", docs_url=None, redoc_url=None, openapi_url=None)
    session = {"history": _new_history(), "pending": None}

    def _trim():
        history = session["history"]
        session["history"] = [history[0]] + history[1:][-2 * MAX_TURNS:]

    def _approve_or_raise(name, argument):
        raise PendingApproval(name, argument)

    def _ask(text):
        if text.lower().startswith("/plan"):
            request = text[5:].strip()
            if not request:
                return ("Usage: /plan followed by your request, "
                        "e.g. /plan summarise the README and save the key points")
            lines = []
            reply = run_plan(chat_fn, request, model, approve=_approve_or_raise,
                             progress_fn=lines.append)
            return "\n\n".join(lines + [reply]) if lines else reply
        pending = session["history"] + [{"role": "user", "content": text}]
        reply = answer_with_tools(chat_fn, pending, model, approve=_approve_or_raise)
        session["history"] = pending + [{"role": "assistant", "content": reply}]
        _trim()
        return reply

    def _finish_pending(allowed):
        pending_write = session["pending"]
        session["pending"] = None
        name, argument, original = pending_write
        if not allowed:
            return "Canceled. Nothing was changed."
        result = run_tool(name, argument)
        conversation = [
            SYSTEM_MESSAGE.copy(),
            {"role": "user", "content": original},
            {"role": "assistant", "content":
             f"TOOL: {name}" + (f" {argument}" if argument else "")},
            {"role": "user", "content": f"Tool result: {result}."},
        ]
        reply = chat_fn(conversation, model=model)
        session["history"] = session["history"] + [
            {"role": "user", "content": f"(approved {name})"},
            {"role": "assistant", "content": reply},
        ]
        _trim()
        return reply

    @app.get("/", response_class=HTMLResponse)
    def index():
        return PAGE

    @app.post("/api/chat")
    def api_chat(body: ChatIn):
        text = body.message.strip()
        try:
            if session["pending"] is not None:
                reply = _finish_pending(text.lower() == "yes")
                return {"reply": reply, "pending_approval": False}
            lowered = text.lower()
            if lowered == "/reset":
                session["history"] = _new_history()
                return {"reply": "Conversation cleared.", "pending_approval": False}
            if lowered == "/tools":
                return {"reply": "Tools: " + ", ".join(sorted(TOOLS)),
                        "pending_approval": False}
            reply = _ask(text)
            return {"reply": reply, "pending_approval": False}
        except PendingApproval as exc:
            shown = (exc.argument or "").strip()
            if len(shown) > 200:
                shown = shown[:200] + "..."
            original = text
            session["pending"] = (exc.name, exc.argument, original)
            return {"reply": (f"AgentForge wants to run '{exc.name}' with: {shown}\n"
                              "Reply yes to allow, anything else cancels."),
                    "pending_approval": True}
        except ChatError as exc:
            return JSONResponse(status_code=502, content={"error": str(exc)})

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.web:app", host="127.0.0.1", port=8000)
