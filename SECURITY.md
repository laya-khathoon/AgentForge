# Security

AgentForge runs on your own computer and is built to stay there.

## What the agent can do

- Read files inside the project folder only. The reader refuses paths that resolve outside it.
- Write one thing: a new note file in `notes/`, and only after you type `yes` at the approval prompt.
- Call the twenty-three tools listed in `app/tools/registry.py`. Nothing else is reachable.

## What it cannot do

- Run shell commands.
- Browse the web.
- Delete or overwrite a file.
- Accept connections from other machines: the local web UI binds to `127.0.0.1`.

## The optional hosted demo

The hosted demo talks to an OpenAI-compatible API instead of local Ollama, so
messages leave the machine and go to that provider. Notes saved there sit on the
host's temporary disk and disappear when the server restarts.

Every visitor gets their own conversation: the chat history and any pending
approval are held behind an HttpOnly session cookie, never shared with another
visitor. With `AGENTFORGE_PUBLIC=1` each address is also limited to 20 messages
an hour, so one visitor cannot use up the model's free quota. Keep the API key
in the host's private settings, never in the repository.

## Reporting a problem

Open an issue at https://github.com/laya-khathoon/AgentForge/issues. For
anything that should not be public, email jannathlaya@gmail.com. Please do not
put a real API key in a report.
