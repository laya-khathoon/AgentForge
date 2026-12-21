# AgentForge

A local-first AI assistant built in Python. **Status: tool-using chat milestone.**
It sends messages to a model running in Ollama on your computer, keeps a short
conversation in memory, and can use thirty-six tools: time, calculator,
`case_convert`, `duration_format`,
read-only file reader, word count, word frequency, unit conversion, date
difference, date arithmetic, time zone conversion, percent change, `stats`,
`base_convert`, `json_check`, `json_format`, `slugify`, `roman_numerals`,
`extract_contacts`, `sort_lines`, `dedupe_lines`, `regex_extract`,
`base64_codec`, `hash_text`, `url_parts`, `ip_check`, `color_convert`,
`weekday_of_date`, `list_notes`, `read_note`, `save_note`, `csv_to_json`,
`number_to_words`, `duration_parse`, `isbn_check`, and `cron_explain`. Only `save_note` writes (a new file in `notes/`), and only after you
type yes. It is not an autonomous agent yet: it cannot browse or run commands.

## What you need

- Python 3.10 or later.
- Ollama installed and running on the same computer.
- A downloaded local Ollama model. The default is `llama3.2:3b`.
  Its model download is about 2 GB; available memory and speed depend on your
  computer. You can choose another installed model with `--model`.

No Python packages, API key, paid API, or account are needed for this local
chat. Internet is needed to install Ollama and download the model initially.

## Run it with Docker

Ollama stays on your computer; the container only runs the web UI and agent
core and reaches Ollama through `OLLAMA_BASE_URL`.

```text
docker build -t agentforge .
docker run --rm -p 8000:8000 agentforge
```

Then open http://127.0.0.1:8000. On Linux, add
`--add-host=host.docker.internal:host-gateway` to the run command.

## A one-command demo

With Ollama running, from the project folder:

```text
python scripts/demo.py
```

The demo asks the time, does a calculation with a tool, and shows the
typed-yes approval gate by offering to save a note.

## First run

1. Install Ollama using its [official instructions](https://docs.ollama.com/quickstart).
2. Open Ollama. In PowerShell or your terminal, download the default model:

   ```text
   ollama pull llama3.2:3b
   ```

3. Get the project, or update an existing copy:

   ```text
   git clone https://github.com/laya-khathoon/AgentForge.git
   cd AgentForge
   ```

   If you already have the project, open its folder and run `git pull` instead.
   Save or commit your own local changes first if Git reports a conflict.

4. From the AgentForge folder, start the chat:

   ```text
   python -m app.main
   ```

   On Windows, use `py -m app.main` if `python` is not available.

5. Type a message after `You:`. The model reply appears after `AgentForge:`.
   `/tools` lists the tools. `/plan your request` breaks a bigger request into numbered steps, shows the plan, and walks it with the tools. `/reset` clears the conversation. `/exit` quits. Ctrl+C also quits.

To use another model that you have downloaded:

```text
python -m app.main --model your-installed-model
```

The shell environment variable `OLLAMA_MODEL` can also set the model name.
This version does not load `.env` files. No credentials belong in the code.

## The web UI

The same chat also runs as a small local web page:

```text
pip install -r requirements.txt
python -m app.web
```

Then open http://127.0.0.1:8000. The page talks to the same agent core and the
same tools, and a write still needs a typed yes as the next message. `/tools`,
`/plan` and `/reset` work in the web chat too. The server binds to 127.0.0.1
only; nothing leaves the machine.

## Run it as a hosted demo

The same web UI can run on a small free host. Local Ollama cannot run on free
hosts, so the hosted version talks to any OpenAI-compatible chat API instead.
The free tier of Google Gemini works. Set these environment variables on the
host:

- `AGENTFORGE_BACKEND=openai`
- `OPENAI_API_KEY` = your API key (kept in the host's private settings, never in the repo)
- `OPENAI_BASE_URL` = optional; defaults to Gemini's OpenAI-compatible endpoint
- `AGENTFORGE_MODEL` = optional; defaults to `gemini-3.5-flash-lite`
- `AGENTFORGE_PUBLIC=1` = turns on a per-visitor limit of 20 messages per hour,
  so one visitor cannot use up the free daily quota
- `PORT` = the port the host assigns (the app reads it automatically)

Start command: `uvicorn app.web:app --host 0.0.0.0 --port $PORT`.

Honest differences from the local version: messages leave the machine and go
to the configured model API, and saved notes live in the host's temporary
disk, so they disappear when the server restarts. The tools are unchanged:
the agent still cannot run commands or browse, the file reader stays
read-only inside the project, and `save_note` still needs a typed yes.

## Tools

A tool is a plain Python function listed in `app/tools/registry.py`. Only listed
names can run. The system prompt tells the model to ask for a tool by replying
`TOOL: tool_name argument`, where the argument is optional. `app/agent/parser.py`
checks the reply, `app/agent/tool_chat.py` runs the tool and gives the result
back to the model. One answer can chain up to 3 tool calls, so the model can
combine tools (for example read a file, then calculate with its contents); at
the cap it must answer with the results it already has.

Current tools:

- `get_current_time` - no argument. Tells the current local date and time.
- `calculate` - argument is one arithmetic expression, for example
  `TOOL: calculate 2 + 3 * 4`. Safe by construction: no `eval()`, only numbers
  and `+ - * / // % **` with parentheses, and oversized operands are refused.
- `read_project_file` - argument is a path relative to the project folder, for
  example `TOOL: read_project_file README.md`. Read-only: it cannot write or
  delete, refuses paths outside the project, hidden files (`.env`, `.git`) and
  non-text files, and truncates files larger than 20 KB.
- `word_count` - argument is some text, for example
  `TOOL: word_count good morning everyone`. Replies with the number of words,
  lines and characters; refuses empty input and text over 20,000 characters.
- `unit_convert` - argument is `<number> <unit> to <unit>`, for example
  `TOOL: unit_convert 5 km to miles`. Converts length (mm, cm, m, km, inch, ft,
  mile), weight (mg, g, kg, oz, lb) and temperature (c, f, k). It uses fixed
  tables, so nothing is evaluated, and it refuses unknown units and mixed kinds.
- `date_diff` - argument is `<date> to <date>` with dates as YYYY-MM-DD, for
  example `TOOL: date_diff 2026-11-27 to 2026-12-25`. Replies with the number
  of days (and weeks) between them, and refuses dates that do not exist.
- `percent_change` - argument is `<old> to <new>`, for example
  `TOOL: percent_change 80 to 100`. Replies with the percentage increase or
  decrease, and refuses a start value of zero.

- `stats` - argument is a list of numbers separated by commas or spaces, for
  example `TOOL: stats 4, 8, 15, 16`. Replies with the count, sum, mean, median,
  minimum and maximum. It refuses empty input, words, `inf`/`nan`, more than 100
  numbers and text over 500 characters.
- `base_convert` - argument is `<number> to <base>`, for example
  `TOOL: base_convert 255 to hex`. The number may start with `0b`, `0o` or `0x`;
  the base is binary, octal, decimal or hex. Replies with the converted whole
  number. It refuses words, decimals, more than 40 digits and text over 100
  characters, and nothing is evaluated.
- `json_check` - argument is a JSON text, for example `TOOL: json_check {"a": 1}`.
  Replies whether it is valid JSON and what it holds: the length of an array or
  the first ten keys of an object. It refuses empty input, text over 2000
  characters and `NaN`/`Infinity`, and nothing is evaluated.
- `slugify` - argument is a title, for example `TOOL: slugify Hello, World!`.
  Replies with a URL-friendly slug: lowercase, accents folded to plain letters,
  words joined by single hyphens, at most 60 characters (cut at a hyphen when
  it can). It refuses empty input, symbols only and text over 200 characters.
- `roman_numerals` - argument is a whole number or a Roman numeral, for
  example `TOOL: roman_numerals 1987` or `TOOL: roman_numerals MCMLXXXVII`.
  Replies with the other form. It refuses numbers outside 1 to 3999 and
  numerals that are not written the classic way (`IIII`, `VX`).
- `extract_contacts` - argument is some text, for example
  `TOOL: extract_contacts write to a@b.com or see https://example.com`. Replies
  with the email addresses and links it found, each listed once and in the
  order they appeared. Nothing is fetched or opened.
- `sort_lines` - argument is text with one item per line, for example
  `TOOL: sort_lines` with `b` and `a` on separate lines. Replies with the lines
  sorted (ignoring case) after dropping blank lines and exact duplicates, and
  says how many it read and how many it dropped.
- `hash_text` - argument is some text, for example `TOOL: hash_text hello world`.
  Replies with the SHA-256 fingerprint of that text and how many characters it
  has, so two texts can be compared without reading them. Only `hashlib` is
  used; it refuses empty input and text over 5000 characters.
- `url_parts` - argument is a full URL, for example
  `TOOL: url_parts https://example.com/page?x=1`. Replies with the scheme,
  host, port (when given), path, query keys and fragment. It only reads the
  address as text and never opens a connection, so nothing is fetched. It
  refuses text without a scheme, spaces, a non-numeric port and text over 500
  characters.
- `list_notes` - no argument, for example `TOOL: list_notes`. Read-only: shows
  the names and sizes of the `.md` and `.txt` files in `notes/` (up to 50), so
  you can see what `save_note` created. It never opens a note.
- `read_note` - argument is a note name, for example `TOOL: read_note ideas.md`.
  Read-only: shows the text of one `.md` or `.txt` note from `notes/` (up to
  4000 characters), and refuses paths, folders and notes that do not exist.
- `save_note` - argument is `<name>.md: <text>` (or `.txt`), for example
  `TOOL: save_note ideas.md: finish phase 4`. The first tool that changes
  something. Before it runs, the chat shows what it wants to do and you must
  type `yes`; anything else cancels. It only creates a new file inside the
  `notes/` folder, never overwrites, refuses folders and odd names, and keeps
  notes under 2000 characters. `notes/` is in `.gitignore`.

- `json_format` - argument is a JSON text, or `minify` and then the JSON, for
  example `TOOL: json_format {"a": 1}`. Replies with the text laid out with two
  spaces of indent, or on one line when asked to minify, and names the
  top-level shape. A parse failure comes back with the line and column.
- `dedupe_lines` - argument is text with one item per line, for example
  `TOOL: dedupe_lines one item per line`. Replies with the lines in the order
  given, the repeats dropped, and the repeated items with their counts.
  `sort_lines` sorts; this one keeps your order.
- `timezone_convert` - argument is `<date> <time> in <zone> to <zone>`, for
  example `TOOL: timezone_convert 2026-12-19 21:57 in Asia/Kolkata to UTC`.
  Replies with the same moment in the target zone, the weekday there, whether
  the day moved, and both offsets. `now` is accepted, and daylight saving comes
  from the machine's zone database.
- `color_convert` - argument is a hex colour or `rgb(r, g, b)`, for example
  `TOOL: color_convert #1f6feb`. Replies with the other form, the HSL values,
  and the contrast of white and of black text, so choosing a button's text
  colour is a decision with a number behind it.
- `weekday_of_date` - argument is a date as YYYY-MM-DD or the word `today`, for
  example `TOOL: weekday_of_date 2026-12-19`. Replies with the weekday, the day
  of the year, the ISO week and the days left in the year.

Try them: ask "what time is it?", "what is 128 times 46?", or
"summarize the README file", "how many words are in this sentence?", or "convert 5 km to miles".

## If something goes wrong

- **Cannot reach Ollama:** open the Ollama app. If it is not serving locally,
  run `ollama serve` in another terminal and leave it running. If it says the
  port is already in use, Ollama may already be running.
- **Model not found:** run `ollama pull llama3.2:3b`, or pass the name of an
  installed model. `ollama list` shows downloaded models.
- **Slow or timed-out reply:** loading a model can take time. The request times
  out after 120 seconds. Try a smaller installed model if needed.
- **Wrong answer:** local models can make mistakes. Check important claims.
- **The model does not use a tool:** small local models sometimes ignore the
  tool instructions. Rephrase the question, or try a larger installed model.

## Privacy and limits

Requests go only to `http://127.0.0.1:11434/api/chat`. The Python app does not
write chat history to disk. It retains the last ten successful turns while
running; `/reset` or quitting clears them. Ollama is a separate program with
its own settings and logs, so do not treat this as a guarantee about all
software on your computer. Replies are displayed as text, never executed.

There is no persistent memory, agent loop, web interface, or deployment yet.
The file tool reads only inside this project folder and can never write. The
only tool that writes is `save_note`, and only after you type yes.

## Run the tests

From the project folder:

```text
python -m pytest -q
```

The suite is 530 tests in 93 files. They use mock responses and need no
running Ollama and no model download. They
cover the HTTP request format, reply parsing, server failures, conversation
history, reset/exit behavior, the model option, the tool parser, the
calculator, the read-only file tool, the approval prompt, the note tool, the
three text tools (`roman_numerals`, `extract_contacts`, `sort_lines`), the
per-visitor web sessions and the tool-using answer loop. Passing
these tests does not prove a real model is installed or working on your laptop.

The web-UI tests need one extra development package, because FastAPI's test
client is built on it:

```text
pip install httpx
```

## Project structure

```text
app/main.py        terminal loop and local Ollama client
app/agent/         parser and tool-using answer loop
app/agent/approval.py  typed-yes prompt for tools that write
app/agent/planner.py   breaks a request into numbered steps and walks them
app/web.py         local web UI over the same agent core (Phase 6)
scripts/demo.py    one-command scripted demo (needs Ollama running)
Dockerfile         image for the web UI; Ollama stays on the host
app/tools/         the tools (clock, calculator, file_reader, note_writer ...) and registry.py
tests/             offline unit tests
.env.example       reserved template; not loaded by this version
requirements.txt   FastAPI and uvicorn for the web UI; the terminal chat needs no packages
```

## Status

All seven roadmap phases are done: local chat, conversation memory, tools,
approved writes, planning, a web UI and packaging. The agent runs fully
locally and every write still needs a typed yes.

Where the rest of the detail lives: `ROADMAP.md` has the seven phases and what
each one added, `CHANGELOG.md` lists every milestone newest first with the date
it landed, and `CONTRIBUTING.md` covers running the tests and adding a tool.

## References

- [Ollama chat API](https://docs.ollama.com/api/chat)
- [Local API introduction](https://docs.ollama.com/api/introduction)
- [Default model: llama3.2:3b](https://ollama.com/library/llama3.2:3b)

## License

MIT. See LICENSE. Model weights have their own license.
