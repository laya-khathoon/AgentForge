# Changelog

Milestones of the build, newest first. The roadmap lives in ROADMAP.md.

## 2026-12-21

Five more read-only tools, each with its own tests: `csv_to_json` turns CSV text
into JSON rows, `number_to_words` writes a whole number out in English,
`duration_parse` reads `1h30m` back as seconds (the inverse of
`duration_format`), `isbn_check` verifies an ISBN-10 or ISBN-13 checksum, and
`cron_explain` says what each field of a five-field cron line means. The
registry now lists thirty-six tools and the suite is 530 tests in 93 files.

## 2026-12-19 - Five more tools, and a tool count that maintains itself

`json_format` lays a JSON text out with two spaces of indent or squeezes it onto
one line, and reports the top-level shape and size. `dedupe_lines` keeps the
order lines were given in while dropping repeats, and names the repeated items
with their counts. `timezone_convert` answers `<date> <time> in <zone> to
<zone>` with the same moment in the target zone, the weekday there, whether the
day moved, and both offsets, taking daylight saving from the machine's zone
database. `color_convert` takes a hex colour or `rgb(r, g, b)` and answers with
the other form, the HSL values and the contrast of white and of black text
against it. `weekday_of_date` gives the weekday, day of the year, ISO week and
days left for a date, or for today. The registry now lists thirty-one tools.

The prompt used to spell the count in a literal and four test files each kept
their own 26-entry number map, so every new tool meant five edits that had to
agree. `app/agent/tool_words.py` now spells the count, the prompt reads it from
the registry and the tests read the same helper. The suite is 469 tests in 88
files.

## 2026-12-17 - A case converter as the twenty-fifth tool

`case_convert` takes a style - snake, kebab, camel or title - a colon and some
text, and answers with the text rewritten in that style. Punctuation runs
collapse to one separator, digits stay, accents fold to plain letters, and the
input is capped at 200 characters. An unknown style, a missing colon and text
that is only symbols each get a plain sentence back instead of an exception.
Seventeen offline tests cover the four styles, the punctuation and accent
handling, and the refusals. The tool-count prompt tests now count up to
twenty-five.

## 2026-12-17 - A duration reader as the twenty-sixth tool

`duration_format` takes a whole number of seconds and answers with hours,
minutes and seconds, leaving out the units that are zero. Thousands separators
are accepted, a decimal, a negative number and anything over a billion seconds
are refused with a sentence, and zero still reads as a duration. Twelve offline
tests cover the results and the refusals. The suite is 426 tests in 81 files.

## 2026-12-15 - regex_extract now matches in bounded time

The tool ran Python's `re` module over a pasted pattern, which a crafted
pattern can push into runaway backtracking: the input caps limited the damage
but did not remove it, and `re` has no timeout. The matcher is now a small
forward scan over a deliberately simple pattern language - characters, the
escapes `\d \D \w \W \s \S \n \t \r`, classes with ranges and negation,
`.`, the anchors `^` and `$`, and one quantifier per piece up to 20. Groups and
alternation are refused, which is the shape every runaway pattern needs, and a
step budget stops anything still expensive with a plain message instead of
hanging. Same tool, same eleven tests, rewritten for the new refusals; the
suite is still 390 tests in 75 files.

## 2026-12-15 - Base64 encode and decode as the twenty-fourth tool

`base64_codec` takes `encode` or `decode` and then the text, and answers with
the base64 form or with the text it decodes back to. Decoding refuses anything
that is not valid base64 (including missing padding and stray characters) and
says so instead of raising; bytes that are not text come back as their hex so
nothing is lost. The text is capped at 20000 characters. Eleven offline tests
cover the round trip, the refusals and the hex fallback. The tool-count prompt
tests now count up to twenty-four, and the suite is 390 tests in 75 files.

## 2026-12-15 - A regex extractor as the twenty-third tool

`regex_extract` takes a pattern, then the text to search, and answers with the
matches it found, each once and in the order they appeared. The pattern cannot
contain a space, so the text can be any length; a pattern over 200 characters
and a text over 4000 are refused, an invalid pattern is reported as invalid
rather than raising, and more than twenty matches are counted and then cut
off. Nothing is fetched and nothing is written. Eleven offline tests cover the
matches, the repeats, an empty result, a bad pattern, the two length limits and
the cap. The tool-count prompt tests now count up to twenty-three, and the
suite is 379 tests in 74 files.

## 2026-12-15 - One conversation per visitor in the web UI

The web UI kept a single chat history and a single pending approval for every
visitor, so on the hosted demo one person's message could appear in the next
person's conversation and one person could approve another person's write.
Each visitor now gets their own conversation behind an HttpOnly session
cookie, and the store is bounded so it cannot grow without limit. Seven new
tests cover the isolation, the cookie, an unknown cookie and the oldest-visitor
drop; the suite is 368 tests in 73 files.

## 2026-12-14 - Roman numerals, contact extraction and line sorting

Three more read-only tools, all standard library. `roman_numerals` turns 1987
into MCMLXXXVII and back, refusing numbers outside 1 to 3999 and numerals that
are not written the classic way (`IIII`, `VX`). `extract_contacts` lists the
email addresses and links in a pasted text, each once and in order, without
fetching anything. `sort_lines` sorts a pasted list, dropping blank lines and
exact duplicates and saying how many it dropped. The tool-count prompt tests
now count up to twenty-two, and the suite is 348 tests in 74 files.

## 2026-12-13 - Word frequency, date arithmetic and IP checks

Three more read-only tools, all standard library. `word_frequency` lists the
five words a text repeats most, ignoring case, punctuation and words shorter
than three letters. `date_add` answers "2026-12-13 plus 30" with the date it
reaches and its weekday, and refuses impossible dates and huge day counts.
`ip_check` says whether a text is a valid IPv4 or IPv6 address and whether it
is loopback, link-local, private, multicast or public, without any network
lookup. The tool-count prompt tests now count up to nineteen, and the three
tools are covered by offline tests for results and refusals.

## 2026-12-09 - Hash and URL tools, a clearer web page

Two more read-only tools. `hash_text` answers with the SHA-256 fingerprint of a
text and its length, so two texts can be compared without reading them.
`url_parts` splits a web address into scheme, host, port, path, query keys and
fragment; it reads the address as text and never fetches it. Both are covered
by offline tests for results and refusals, and the tool-count prompt tests now
count up to sixteen.

The web page is rebuilt: a labelled header, one bubble per message with a
sender chip, example-command chips, a text box that grows as you type,
Enter-to-send (Shift+Enter for a new line), a disabled Send while a reply is
on its way, a light theme that follows the system setting, and screen-reader
labels on the conversation log.

## 2026-12-08 - Slugify tool

A fourteenth tool, `slugify`: turns a title into a URL-friendly slug. It
lowercases, folds accented letters to plain ones, joins words with single
hyphens and keeps at most 60 characters, cutting at a hyphen when it can. It
refuses empty input, symbols only and text over 200 characters. The tool-count
prompt tests now count up to fourteen. Covered by offline tests for results,
accents, the length cap, refusals, repeatability and the chat loop.

## 2026-12-07 - JSON check tool

A thirteenth tool, `json_check`: says whether a text is valid JSON and what it
holds (an array's length, or the first ten keys of an object). Only
`json.loads` is used, nothing is evaluated, and `NaN`/`Infinity` are refused
because they are not valid JSON. It refuses empty input and text over 2000
characters. The tool-count prompt tests now count up to thirteen. Covered by
offline tests for results, refusals, arrays, objects, the registry and the chat
loop.

## 2026-12-05 - Packaging (Phase 7)

A Dockerfile for the web UI and agent core (Ollama stays on the host and is
reached through the new `OLLAMA_BASE_URL` setting), a .dockerignore, and
`python scripts/demo.py`: a one-command scripted demo that asks the time,
calculates with a tool and shows the typed-yes approval gate. Covered by
offline tests for the URL override and the demo's moving parts. The Docker
image itself is not built by the offline tests.

## 2026-12-05 - Web UI (Phase 6)

A small local web page (`python -m app.web`, then http://127.0.0.1:8000) on top
of the same agent core: the terminal commands (`/tools`, `/plan`, `/reset`)
work, history is kept per session, and a write tool still needs a typed yes as
the next message before it runs. The server binds to 127.0.0.1 only and adds
no API docs endpoints. New dependencies: FastAPI and uvicorn, in
requirements.txt. Covered by offline tests through a test client: page,
replies, history, commands, message limits and the approval flow.

## 2026-12-05 - Planning (Phase 5)

The `/plan` command breaks a bigger request into up to five numbered steps,
shows the plan, and walks each step with the same tool-using answer loop as a
normal message. The plan is text a person reads, never code to run, and a
write inside any step still needs the typed yes. When the model cannot produce
a numbered plan, the request falls back to one normal answer. Covered by
offline tests for plan parsing, step walking, the approval gate inside a plan
and the terminal command.

## 2026-12-05 - Base convert tool

A twelfth tool, `base_convert`: converts a whole number between binary, octal,
decimal and hex, for example `255 to hex` gives `0xff`. Numbers may start with
`0b`, `0o` or `0x`. Only `int()` with an explicit base is used, nothing is
evaluated. It refuses empty input, words, decimals, more than 40 digits and
text over 100 characters. Covered by offline tests for results, refusals, the
registry and the chat loop.

## 2026-12-04 - Stats tool

An eleventh tool, `stats`: gives the count, sum, mean, median, minimum and
maximum of a list of numbers separated by commas or spaces. Only float parsing
is used, nothing is evaluated. It refuses empty input, words, infinity and NaN,
more than 100 numbers and text over 500 characters. Covered by offline tests
for results, refusals, the registry and the chat loop.

## 2026-12-02 - Read note tool

A tenth tool, `read_note`: read-only, shows the text of one saved note from
`notes/`, so a note can be written, listed and read back without leaving the
chat. It refuses paths, folders and odd names, says when a note is missing or
empty, and caps long notes at 4000 characters. Covered by offline tests for
results, refusals, the registry and the chat loop.

## 2026-12-01 - List notes tool

A ninth tool, `list_notes`: read-only, shows the notes saved in `notes/` with
their sizes, so you can see what `save_note` created. It skips other files and
folders, caps the list at 50 and needs no approval. Covered by offline tests.

## 2026-12-01 - Approved actions (Phase 4)

The first tool that changes something: `save_note` creates a new note file
inside `notes/`. Before it runs, the chat shows the request and the user must
type yes; anything else cancels and the model is told the user declined. It
never overwrites, refuses folders and odd names, and limits note size. Write
tools are listed in `WRITE_TOOLS` and are declined when no approval function is
given. The tool prompt now names all eight tools. Covered by offline tests.

## 2026-11-30 - Percent change tool

A seventh safe tool, `percent_change`: gives the percentage increase or
decrease between two numbers. It refuses a zero start, non-numbers (including
inf and nan) and oversized input, with offline tests for results, errors, the
registry and the chat loop.

## 2026-11-27 - Date difference tool

A sixth safe tool, `date_diff`: counts the days (and weeks) between two
YYYY-MM-DD dates. It refuses impossible dates and oversized input, and has
offline tests for results, errors, the registry and the chat loop.

## 2026-11-26 - Unit convert tool

A fifth safe tool, `unit_convert`: converts length, weight and temperature
with fixed lookup tables. Offline tests cover the maths, the error messages,
the registry and the chat loop.

## 2026-11-24 - Word count tool

A fourth safe tool, `word_count`: counts words, lines and characters in a
text. It refuses empty input and text over 20,000 characters. Registered,
described to the model and covered by offline tests.

## 2026-11-22 - Chained tool calls

One answer can now chain up to 3 tool calls (`MAX_TOOL_CALLS` in
`app/agent/tool_chat.py`), so the model can combine tools, for example read a
file and then calculate with its contents. After the cap it must answer with
the results it already has. Covered by offline tests.

## 2026-11-21 - Calculator and file reader tools

Two more safe tools: `calculate` (arithmetic without `eval`) and
`read_project_file` (read-only, project folder only, hidden files refused).

## 2026-11-17 - Tool-using chat

The model can ask for a tool by replying `TOOL: name argument`; only names in
the registry can run. First tool: `get_current_time`. `/tools` lists the
tools in the chat.

## 2026-11-16 - Local chat with memory

Terminal chat with a local Ollama model, keeping a bounded session history so
follow-up questions work. `/reset` clears the conversation, `/exit` quits.

## 2026-10-12 - Project setup

Initial project skeleton.
