# AgentForge roadmap

Seven phases from a local terminal chat to a demo-able autonomous agent. The
rule for every phase: the model's output is data, never code to run, and every
new capability gets offline tests before the next one starts.

## Phase 1 - Local chat (done)

Send one message to a local Ollama model over HTTP and print the reply.
No packages, no API key.

## Phase 2 - Conversation (done)

Keep the last ten turns in memory so follow-up questions work.
`/reset` clears, `/exit` quits.

## Phase 3 - Tools (done)

The model asks for a tool with `TOOL: tool_name argument`; only names in the
registry can run. Done: `get_current_time`, `calculate`, `read_project_file`
(read-only, project folder only), `word_count`, `unit_convert`, `date_diff`, `percent_change`, `stats`, `base_convert`, `json_check`, `slugify`, `hash_text`, `url_parts`, `word_frequency`, `date_add`, `ip_check`, `roman_numerals`, `extract_contacts`, `sort_lines`. One answer can now chain up to 3 tool calls
(`MAX_TOOL_CALLS` in `app/agent/tool_chat.py`); after the cap the model must
answer with the results it has. Phase 3 is done.

## Phase 4 - Approved actions (done)

A tool that can change something: `save_note` writes a new note file in
`notes/`. Every write needs a typed yes from the user first (`WRITE_TOOLS`,
`app/agent/approval.py`). `list_notes` shows what was saved and `read_note` reads one note back. Next: Phase 5, planning.

## Phase 5 - Planning (done)

Break a bigger request into steps, show the plan, and walk it with the tools.
Still local, still approval-gated for anything that writes.

## Phase 6 - Interface (done)

A small web UI (FastAPI + a simple page) on top of the same agent core, so the
chat is not tied to the terminal.

## Phase 7 - Packaging (done)

Docker image and a short demo script, so the whole agent runs with one command
on a fresh machine.
