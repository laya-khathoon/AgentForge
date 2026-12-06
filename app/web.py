"""A small web UI on top of the same agent core (Phase 6).

Run it with:  uvicorn app.web:app --host 127.0.0.1 --port 8000
or simply:    python -m app.web
Then open http://127.0.0.1:8000 in a browser.

The web chat uses the same tool loop as the terminal. A write tool still
needs approval: the reply asks, and only typing yes as the next message runs
it. Everything stays on the local machine; bind to 127.0.0.1 only.
"""
import os
import time
from collections import deque

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

from app.agent.planner import run_plan
from app.agent.tool_chat import answer_with_tools
from app.main import (MAX_TURNS, ChatError, backend_name, chat, default_model,
                      system_message)
from app.tools.registry import TOOLS, run_tool

MAX_MESSAGE_CHARS = 4000

# Public-demo guard: when AGENTFORGE_PUBLIC=1, each visitor (by IP) can send
# at most RATE_LIMIT messages per RATE_WINDOW_SECONDS, so one visitor cannot
# burn the hosted model's free daily quota. In-memory; resets on restart.
RATE_LIMIT = 20
RATE_WINDOW_SECONDS = 3600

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
<header>AgentForge<small>__SUBTITLE__</small></header>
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


LOCAL_SUBTITLE = "local chat over Ollama - nothing leaves this machine"
HOSTED_SUBTITLE = ("hosted demo - messages go to the configured model API; "
                   "notes are temporary and reset when the server restarts")


def page_html():
    subtitle = HOSTED_SUBTITLE if backend_name() == "openai" else LOCAL_SUBTITLE
    return PAGE.replace("__SUBTITLE__", subtitle)


def _new_history():
    return [system_message().copy()]


def create_app(chat_fn=None, model=None):
    """Build the web app around one chat session. chat_fn is the model call."""
    if chat_fn is None:
        chat_fn = chat
    if model is None:
        model = default_model()
    app = FastAPI(title="AgentForge", docs_url=None, redoc_url=None, openapi_url=None)
    visitors = {}

    def _rate_limited(request):
        if os.environ.get("AGENTFORGE_PUBLIC") != "1":
            return False
        forwarded = request.headers.get("x-forwarded-for", "")
        ip = (forwarded.split(",")[0].strip()
              or (request.client.host if request.client else "unknown"))
        now = time.time()
        hits = visitors.setdefault(ip, deque())
        while hits and now - hits[0] > RATE_WINDOW_SECONDS:
            hits.popleft()
        if len(hits) >= RATE_LIMIT:
            return True
        hits.append(now)
        return False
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
            system_message().copy(),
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
        return page_html()

    @app.post("/api/chat")
    def api_chat(body: ChatIn, request: Request):
        if _rate_limited(request):
            return JSONResponse(status_code=429, content={
                "error": "Slow down: this demo allows "
                         f"{RATE_LIMIT} messages per hour per visitor."})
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
    host = os.environ.get("AGENTFORGE_HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run("app.web:app", host=host, port=port)
