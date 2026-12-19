"""Twenty-seventh AgentForge tool: tidy or compact a JSON text.

Argument format: the JSON itself, or `minify` and then the JSON, for example
`{"a": 1, "b": [2, 3]}`. `json_check` answers whether a text is JSON; this tool
answers with the same text laid out or squeezed. Only the standard library is
used.
"""

from __future__ import annotations

import json

_MAX_INPUT_CHARS = 20000
_MAX_OUTPUT_CHARS = 4000
_MINIFY_WORD = "minify"


def _describe(value) -> str:
    """Return a short description of the top-level JSON value."""
    if isinstance(value, dict):
        count = len(value)
        return f"an object with {count} key" if count == 1 else f"an object with {count} keys"
    if isinstance(value, list):
        count = len(value)
        return f"a list of {count} item" if count == 1 else f"a list of {count} items"
    if isinstance(value, str):
        return "a string"
    if isinstance(value, bool):
        return "true" if value else "false"
    if value is None:
        return "null"
    return "a number"


def json_format(argument: str | None = None) -> str:
    """Return the JSON text pretty-printed, or on one line when asked to minify."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot format JSON: paste the JSON text"
    if not argument or not argument.strip():
        return 'No JSON given. Try something like: {"a": 1}'
    if len(argument) > _MAX_INPUT_CHARS:
        return f"Input too long (limit {_MAX_INPUT_CHARS} characters)"
    text = argument.strip()
    compact = False
    if text.lower().startswith(_MINIFY_WORD):
        compact = True
        text = text[len(_MINIFY_WORD):].strip()
        if not text:
            return 'Nothing to minify. Try: minify { "a": 1 }'
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        return f"That is not valid JSON: {exc.msg} at line {exc.lineno}, column {exc.colno}"
    if compact:
        formatted = json.dumps(parsed, separators=(",", ":"), ensure_ascii=False)
        label = "Minified JSON"
    else:
        formatted = json.dumps(parsed, indent=2, ensure_ascii=False)
        label = "Pretty-printed JSON"
    size = len(formatted)
    if size > _MAX_OUTPUT_CHARS:
        formatted = formatted[:_MAX_OUTPUT_CHARS] + "\n... (cut at the output limit)"
    return f"{label} ({size} characters, {_describe(parsed)}):\n{formatted}"
