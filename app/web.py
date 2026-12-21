"""A small web UI on top of the same agent core (Phase 6).

Run it with:  uvicorn app.web:app --host 127.0.0.1 --port 8000
or simply:    python -m app.web
Then open http://127.0.0.1:8000 in a browser.

The web chat uses the same tool loop as the terminal. A write tool still
needs approval: the reply asks, and only typing yes as the next message runs
it. Each visitor gets their own conversation, kept in a session cookie, so
people sharing a hosted demo never see each other's messages or approvals.
Everything stays on the local machine; bind to 127.0.0.1 only.
"""
import os
import secrets
import time
from collections import deque

from fastapi import FastAPI, Request, Response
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

# Every visitor gets their own conversation, keyed by this cookie. Before this
# each visitor shared one session, so one person's message could land in the
# next person's chat and one person could approve another person's pending
# write. The store lives in memory and is bounded: when it fills up the oldest
# visitor is dropped and simply starts a new conversation.
SESSION_COOKIE = "af_session"
SESSION_MAX_AGE = 6 * 60 * 60
MAX_SESSIONS = 500

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AgentForge</title>
<style>
  :root {
    --bg:#0e1116; --panel:#161c24; --panel-2:#1c242e; --line:#26313d;
    --text:#e9eef4; --muted:#93a1b0; --accent:#3b82f6; --accent-soft:#1e3a5f;
    --you:#1d4ed8; --radius:14px;
  }
  @media (prefers-color-scheme: light) {
    :root { --bg:#f4f6fa; --panel:#ffffff; --panel-2:#e9eef5; --line:#d8e0ea;
            --text:#16202b; --muted:#5b6b7c; --accent:#1d4ed8; --accent-soft:#e2ecff; }
  }
  * { box-sizing:border-box; }
  body { margin:0; font:15px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif;
         background:var(--bg); color:var(--text); min-height:100vh;
         display:flex; flex-direction:column; }
  header { display:flex; align-items:center; gap:10px; padding:14px 20px;
           background:var(--panel); border-bottom:1px solid var(--line);
           position:sticky; top:0; z-index:5; }
  .dot { width:9px; height:9px; border-radius:50%; background:#22c55e; flex:none; }
  header h1 { font-size:16px; margin:0; letter-spacing:.2px; }
  header small { color:var(--muted); font-weight:400; font-size:13px; }
  main { flex:1; width:100%; max-width:820px; margin:0 auto; padding:18px;
         display:flex; flex-direction:column; min-height:0; }
  #log { flex:1; overflow-y:auto; display:flex; flex-direction:column; gap:12px;
         padding-right:4px; }
  .row { display:flex; gap:10px; align-items:flex-end; }
  .row.you { flex-direction:row-reverse; }
  .who { width:26px; height:26px; border-radius:8px; flex:none; display:grid;
         place-items:center; font-size:11px; font-weight:700; color:#fff;
         background:var(--accent); }
  .row.bot .who { background:var(--panel-2); color:var(--muted); }
  .msg { max-width:70ch; padding:11px 14px; border-radius:var(--radius);
         white-space:pre-wrap; word-break:break-word; background:var(--panel);
         border:1px solid var(--line); box-shadow:0 1px 2px rgba(0,0,0,.10); }
  #log:empty::before { content:"Ask a question, or pick a starter below.";
         align-self:center; margin:auto; color:var(--muted); font-size:14px; }
  .row.you .msg { background:var(--you); border-color:transparent; color:#fff; }
  .sys { align-self:center; color:var(--muted); font-size:13px; text-align:center; }
  .copy { flex:none; border:1px solid var(--line); background:transparent;
          color:var(--muted); border-radius:8px; padding:4px 8px; font-size:12px;
          cursor:pointer; align-self:center; }
  .copy:hover { color:var(--text); border-color:var(--accent); }
  .chips { display:flex; flex-wrap:wrap; gap:8px; padding:10px 0 2px; }
  .chip { border:1px solid var(--line); background:var(--panel); color:var(--text);
          border-radius:999px; padding:6px 12px; font-size:13px; cursor:pointer; }
  .chip:hover { background:var(--accent-soft); border-color:var(--accent); }
  form { display:flex; gap:10px; padding-top:10px; }
  textarea { flex:1; resize:none; min-height:48px; max-height:160px; padding:12px 14px;
             border-radius:12px; border:1px solid var(--line); background:var(--panel);
             color:var(--text); font:inherit; }
  textarea:focus { border-color:var(--accent); outline:none;
                   box-shadow:0 0 0 3px var(--accent-soft); }
  button.send { padding:0 20px; border-radius:12px; border:0; background:var(--accent);
                color:#fff; font-weight:600; cursor:pointer; }
  button.send:hover:not(:disabled) { filter:brightness(1.08); }
  button.send:disabled { opacity:.5; cursor:not-allowed; }
  .hint { color:var(--muted); font-size:12px; padding-top:6px; }
  .sr { position:absolute; left:-9999px; width:1px; height:1px; overflow:hidden; }
  :focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
  @media (max-width:600px) { main { padding:12px; } .msg { max-width:100%; }
    .chips { flex-wrap:nowrap; overflow-x:auto; scroll-snap-type:x proximity; }
    .chip { flex:none; scroll-snap-align:start; } }
  @media (prefers-reduced-motion: reduce) { * { transition:none !important; } }
</style>
</head>
<body>
<header><span class="dot" aria-hidden="true"></span><h1>AgentForge</h1><small>__SUBTITLE__</small></header>
<main>
<div id="log" role="log" aria-live="polite" aria-label="Conversation"></div>
<div class="chips" id="chips">
  <button class="chip" type="button">/tools</button>
  <button class="chip" type="button">what time is it?</button>
  <button class="chip" type="button">summarise the README file</button>
  <button class="chip" type="button">1987 in Roman numerals</button>
  <button class="chip" type="button">find the emails in this text</button>
  <button class="chip" type="button">/reset</button>
</div>
<form id="f">
  <label class="sr" for="t">Message</label>
  <textarea id="t" rows="1" autocomplete="off" placeholder="Type a message. Commands: /tools /plan /reset"></textarea>
  <button class="send" id="s" type="submit">Send</button>
</form>
<div class="hint">Enter sends, Shift+Enter adds a line. A write tool asks first: reply yes to allow.</div>
</main>
<script>
const log = document.getElementById('log');
const box = document.getElementById('t');
const send = document.getElementById('s');
function add(text, cls) {
  const row = document.createElement('div');
  row.className = 'row ' + cls;
  const who = document.createElement('span');
  who.className = 'who'; who.setAttribute('aria-hidden', 'true');
  who.textContent = cls === 'you' ? 'You' : 'AF';
  const msg = document.createElement('div');
  msg.className = 'msg'; msg.textContent = text;
  row.append(who, msg);
  if (cls === 'bot') {
    const copy = document.createElement('button');
    copy.type = 'button'; copy.className = 'copy';
    copy.setAttribute('aria-label', 'Copy reply');
    copy.textContent = 'Copy';
    copy.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(msg.textContent);
        copy.textContent = 'Copied';
      } catch (err) {
        copy.textContent = 'Press Ctrl+C';
      }
      setTimeout(() => { copy.textContent = 'Copy'; }, 1500);
    });
    row.append(copy);
  }
  log.appendChild(row); log.scrollTop = log.scrollHeight;
  return msg;
}
function note(text) {
  const d = document.createElement('div');
  d.className = 'sys'; d.textContent = text;
  log.appendChild(d); log.scrollTop = log.scrollHeight;
}
function grow() {
  box.style.height = 'auto';
  box.style.height = Math.min(box.scrollHeight, 160) + 'px';
}
box.addEventListener('input', grow);
document.querySelectorAll('.chip').forEach((chip) => {
  chip.addEventListener('click', () => { box.value = chip.textContent; box.focus(); });
});
note('AgentForge web chat. Commands: /tools, /plan <request>, /reset.');
document.getElementById('f').addEventListener('submit', async (e) => {
  e.preventDefault();
  const text = box.value.trim();
  if (!text || send.disabled) return;
  box.value = ''; grow();
  add(text, 'you');
  const waiting = add('Thinking...', 'bot');
  send.disabled = true;
  try {
    const r = await fetch('/api/chat', { method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({message: text}) });
    const data = await r.json();
    waiting.textContent = data.reply || data.error || 'No reply.';
  } catch (err) {
    waiting.textContent = 'Could not reach the server.';
  } finally {
    send.disabled = false; box.focus();
    log.scrollTop = log.scrollHeight;
  }
});
box.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    document.getElementById('f').requestSubmit();
  }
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
    sessions = {}

    def _set_session_cookie(response, token):
        response.set_cookie(
            SESSION_COOKIE, token, max_age=SESSION_MAX_AGE, httponly=True,
            samesite="lax", secure=os.environ.get("AGENTFORGE_PUBLIC") == "1",
        )

    def _visitor_session(request):
        """Return (token, session, is_new) for this visitor's cookie.

        A request without a known cookie starts an empty conversation, so two
        people using the same demo never share history or a pending approval.
        """
        token = request.cookies.get(SESSION_COOKIE)
        if token and token in sessions:
            return token, sessions[token], False
        token = secrets.token_urlsafe(24)
        sessions[token] = {"history": _new_history(), "pending": None}
        while len(sessions) > MAX_SESSIONS:
            sessions.pop(next(iter(sessions)))
        return token, sessions[token], True

    def _trim(session):
        history = session["history"]
        session["history"] = [history[0]] + history[1:][-2 * MAX_TURNS:]

    def _approve_or_raise(name, argument):
        raise PendingApproval(name, argument)

    def _ask(session, text):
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
        _trim(session)
        return reply

    def _finish_pending(session, allowed):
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
        _trim(session)
        return reply

    @app.get("/", response_class=HTMLResponse)
    def index():
        return page_html()

    @app.post("/api/chat")
    def api_chat(body: ChatIn, request: Request, response: Response):
        if _rate_limited(request):
            return JSONResponse(status_code=429, content={
                "error": "Slow down: this demo allows "
                         f"{RATE_LIMIT} messages per hour per visitor."})
        token, session, is_new = _visitor_session(request)
        if is_new:
            _set_session_cookie(response, token)
        text = body.message.strip()
        try:
            if session["pending"] is not None:
                reply = _finish_pending(session, text.lower() == "yes")
                return {"reply": reply, "pending_approval": False}
            lowered = text.lower()
            if lowered == "/reset":
                session["history"] = _new_history()
                return {"reply": "Conversation cleared.", "pending_approval": False}
            if lowered == "/tools":
                return {"reply": "Tools: " + ", ".join(sorted(TOOLS)),
                        "pending_approval": False}
            reply = _ask(session, text)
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
            error = JSONResponse(status_code=502, content={"error": str(exc)})
            if is_new:
                _set_session_cookie(error, token)
            return error

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    host = os.environ.get("AGENTFORGE_HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run("app.web:app", host=host, port=port)
