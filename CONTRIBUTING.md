# Contributing

AgentForge is a small personal project, so this stays short.

## Before you change anything

- Python 3.10 or newer.
- `pip install -r requirements.txt` for the web UI. The terminal chat needs no packages.
- `pip install httpx` to run the web-UI tests.
- Ollama running with a model pulled (`ollama pull llama3.2:3b`) if you want a real reply. The tests do not need it.

## Run the tests

```text
python -m unittest discover -s tests -t . -v
```

All 279 tests are offline. They use mock replies, so they pass without Ollama
and without a model download.

## Adding a tool

1. Write the function under `app/tools/` and return a short string.
2. Register its name in `app/tools/registry.py`. Only names in `TOOLS` can run.
3. If it writes anything, send it through the typed-yes approval gate and test the refusal path too.
4. Add it to the list in `README.md` and to the tool-count tests, which compare the prompt against `TOOLS`.
5. Add a test file under `tests/` covering the normal result and at least one refusal.

## Style

- Standard library first. The terminal chat must stay dependency-free.
- No silent writes, no shell execution, and no network calls from a tool.
- Keep the README wording and the tool's own help message saying the same thing.

## Commits

One change per commit, with a message that says what changed and why. Tests pass
before anything lands on `main`.
