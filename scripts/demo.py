#!/usr/bin/env python3
"""A short scripted demo of AgentForge: one command, three turns.

Run from the project folder with Ollama running:

    python scripts/demo.py            # uses the default model
    python scripts/demo.py --model llama3.2:1b

The demo asks the time, does a calculation, then shows the typed-yes approval
gate by asking to save a note (answer yes or no when prompted). It uses the
real local model, so replies vary; the point is to show the flow end to end.
"""
import argparse
import json
import sys
from urllib.error import URLError
from urllib.request import urlopen

sys.path.insert(0, __file__.rsplit("/", 2)[0])  # allow running from anywhere

from app.agent.approval import ask_approval
from app.agent.tool_chat import answer_with_tools
from app.main import DEFAULT_MODEL, SYSTEM_MESSAGE, ChatError, chat, chat_url


def ollama_tags_url():
    return chat_url().rsplit("/api/chat", 1)[0] + "/api/tags"


def check_ollama():
    try:
        with urlopen(ollama_tags_url(), timeout=5):
            return True
    except (URLError, OSError, ValueError):
        return False


def run_turn(history, text, model):
    print(f"You: {text}")
    history.append({"role": "user", "content": text})
    reply = answer_with_tools(chat, history, model, approve=ask_approval)
    print(f"AgentForge: {reply}\n")
    history.append({"role": "assistant", "content": reply})


def main():
    parser = argparse.ArgumentParser(description="Run the AgentForge demo.")
    parser.add_argument("--model", default=DEFAULT_MODEL,
                        help="An installed Ollama model (default: %(default)s).")
    args = parser.parse_args()

    if not check_ollama():
        print("Cannot reach Ollama at " + ollama_tags_url())
        print("Open Ollama (or run: ollama serve), pull the model "
              f"(ollama pull {args.model}), then run this demo again.")
        return 1

    history = [SYSTEM_MESSAGE.copy()]
    try:
        run_turn(history, "What time is it right now?", args.model)
        run_turn(history, "Use a tool to calculate 12 * 8 + 4.", args.model)
        run_turn(history, "Save a note called demo.md saying: AgentForge demo worked.",
                 args.model)
    except ChatError as exc:
        print(f"Error: {exc}")
        return 1
    print("Demo finished. Try the full chat with: python -m app.main")
    return 0


if __name__ == "__main__":
    sys.exit(main())
