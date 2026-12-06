"""A local terminal chat for AgentForge. Requires a running Ollama server."""
import argparse
import json
import os
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.agent.approval import ask_approval
from app.agent.planner import run_plan
from app.agent.tool_chat import TOOL_PROMPT, answer_with_tools
from app.tools.registry import TOOLS

DEFAULT_CHAT_URL = "http://127.0.0.1:11434/api/chat"
DEFAULT_MODEL = "llama3.2:3b"
MAX_TURNS = 10

# Hosted backend: any OpenAI-compatible chat API. The default points at the
# free tier of Google Gemini's OpenAI-compatible endpoint.
OPENAI_DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"
DEFAULT_HOSTED_MODEL = "gemini-3.5-flash-lite"


def backend_name():
    """Which model backend answers: 'ollama' (default) or 'openai'."""
    return os.environ.get("AGENTFORGE_BACKEND", "ollama").strip().lower() or "ollama"


def default_model():
    """The model for the active backend, overridable with AGENTFORGE_MODEL."""
    if backend_name() == "openai":
        return os.environ.get("AGENTFORGE_MODEL") or DEFAULT_HOSTED_MODEL
    return os.environ.get("AGENTFORGE_MODEL") or os.environ.get("OLLAMA_MODEL") or DEFAULT_MODEL


def chat_url():
    """The Ollama chat endpoint, overridable for containers via OLLAMA_BASE_URL."""
    base = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    return base + "/api/chat"


def system_message():
    """The system instruction, worded honestly for where the app runs."""
    if backend_name() == "openai":
        intro = ("You are AgentForge, a helpful chat assistant running as a "
                 "public demo. Be clear and honest. ")
    else:
        intro = ("You are AgentForge, a helpful local chat assistant. "
                 "Be clear and honest. ")
    return {
        "role": "system",
        "content": (
            intro
            + "You cannot run commands or browse the web. Do not claim you did. "
            "You can only read project files through your read_project_file tool. "
            "You can only save notes through your save_note tool, and only after the user types yes. "
            "You can list saved notes with list_notes and read one back with read_note. "
            + TOOL_PROMPT
        ),
    }


SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are AgentForge, a helpful local chat assistant. Be clear and honest. "
        "You cannot run commands or browse the web. Do not claim you did. "
        "You can only read project files through your read_project_file tool. "
        "You can only save notes through your save_note tool, and only after the user types yes. "
        "You can list saved notes with list_notes and read one back with read_note. "
         + TOOL_PROMPT
    ),
}


class ChatError(Exception):
    """An expected model/server failure that can be shown in the terminal."""


def chat(messages, model=None):
    """Get one non-streaming answer from the active backend."""
    model = model or default_model()
    if backend_name() == "openai":
        return _chat_openai(messages, model)
    return _chat_ollama(messages, model)


def _chat_openai(messages, model):
    """One answer from an OpenAI-compatible chat API; never run model output."""
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        raise ChatError("The hosted model is not configured "
                        "(the server has no OPENAI_API_KEY).")
    base = os.environ.get("OPENAI_BASE_URL", OPENAI_DEFAULT_BASE_URL).rstrip("/")
    payload = json.dumps({"model": model, "messages": messages, "stream": False})
    request = Request(base + "/chat/completions", data=payload.encode("utf-8"),
                      headers={"Content-Type": "application/json",
                               "Authorization": "Bearer " + key}, method="POST")
    try:
        with urlopen(request, timeout=120) as response:
            data = json.load(response)
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise ChatError("The hosted model rejected its API key.") from exc
        if exc.code == 404:
            raise ChatError(f"Hosted model not found: {model}") from exc
        if exc.code == 429:
            raise ChatError("The hosted model is busy or rate limited. "
                            "Try again in a minute.") from exc
        raise ChatError(f"The hosted model returned HTTP {exc.code}.") from exc
    except (URLError, TimeoutError, socket.timeout) as exc:
        raise ChatError("Cannot reach the hosted model or the reply timed out. "
                        "Try again.") from exc
    except (ValueError, UnicodeError) as exc:
        raise ChatError("The hosted model returned an unreadable response. "
                        "Try again.") from exc

    choices = data.get("choices") if isinstance(data, dict) else None
    message = choices[0].get("message") if choices else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content.strip():
        raise ChatError("The hosted model returned no text. Try again.")
    return content.strip()


def _chat_ollama(messages, model):
    """Get one non-streaming answer from local Ollama; never run model output."""
    payload = json.dumps({"model": model, "messages": messages, "stream": False})
    request = Request(chat_url(), data=payload.encode("utf-8"),
                      headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=120) as response:
            data = json.load(response)
    except HTTPError as exc:
        if exc.code == 404:
            raise ChatError(f"Model not found. Run: ollama pull {model}") from exc
        raise ChatError(f"Ollama returned HTTP {exc.code}. Check the Ollama app.") from exc
    except (URLError, TimeoutError, socket.timeout) as exc:
        raise ChatError("Cannot reach Ollama or the reply timed out. "
                        "Open Ollama, or run ollama serve, then try again.") from exc
    except (ValueError, UnicodeError) as exc:
        raise ChatError("Ollama returned an unreadable response. Try again.") from exc

    message = data.get("message") if isinstance(data, dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content.strip():
        raise ChatError("Ollama returned no text. Try another prompt or model.")
    return content.strip()


def run_chat(model, input_fn=input, output_fn=print, chat_fn=chat, approve_fn=None):
    """Interactive session; history lives in memory only and is size-limited."""
    where = "local" if backend_name() != "openai" else "hosted"
    output_fn(f"AgentForge {where} chat")
    output_fn(f"Model: {model}. Commands: /tools, /plan <request>, /reset, /exit")
    output_fn("Tools: " + ", ".join(sorted(TOOLS)) +
              ". The file tool is read-only and stays inside the project folder. "
              "save_note only writes inside notes/ after you type yes.")
    if approve_fn is None:
        def approve_fn(name, argument):
            return ask_approval(name, argument, input_fn=input_fn, output_fn=output_fn)
    history = [system_message().copy()]
    while True:
        try:
            text = input_fn("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            output_fn("Goodbye.")
            return
        if not text:
            continue
        if text.lower() in ("/exit", "/quit"):
            output_fn("Goodbye.")
            return
        if text.lower() == "/tools":
            output_fn("Tools: " + ", ".join(sorted(TOOLS)))
            continue
        if text.lower() == "/reset":
            history = [system_message().copy()]
            output_fn("Conversation cleared.")
            continue
        if text.lower().startswith("/plan"):
            request = text[5:].strip()
            if not request:
                output_fn("Usage: /plan followed by your request, "
                          "e.g. /plan summarise the README and save the key points")
                continue
            try:
                reply = run_plan(chat_fn, request, model, approve=approve_fn,
                                 progress_fn=output_fn)
            except ChatError as exc:
                output_fn(f"Error: {exc}")
                continue
            output_fn(f"AgentForge: {reply}")
            history = history + [{"role": "user", "content": text},
                                 {"role": "assistant", "content": reply}]
            history = [history[0]] + history[1:][-2 * MAX_TURNS:]
            continue
        pending = history + [{"role": "user", "content": text}]
        try:
            reply = answer_with_tools(chat_fn, pending, model, approve=approve_fn)
        except ChatError as exc:
            output_fn(f"Error: {exc}")
            continue
        except KeyboardInterrupt:
            output_fn("Reply canceled. Goodbye.")
            return
        output_fn(f"AgentForge: {reply}")
        history = pending + [{"role": "assistant", "content": reply}]
        # Keep only complete user/assistant turns plus the system instruction.
        history = [history[0]] + history[1:][-2 * MAX_TURNS:]


def main():
    parser = argparse.ArgumentParser(description="Chat with a local Ollama model.")
    parser.add_argument("--model", default=None,
                        help="Model to use (default depends on the backend: "
                             "llama3.2:3b for local Ollama).")
    args = parser.parse_args()
    run_chat(args.model or default_model())
    return


if __name__ == "__main__":
    main()
