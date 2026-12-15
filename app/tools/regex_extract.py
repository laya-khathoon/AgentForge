r"""Twenty-third AgentForge tool: find every match of a pattern in a text.

Argument format: the pattern first, then a space, then the text, for example
`\d{4}-\d{2}-\d{2} paid on 2026-12-15 and again on 2027-01-02`. The pattern
cannot contain a space. Nothing is fetched and nothing is written: the pattern
only runs against the text you paste.
"""

from __future__ import annotations
import re

_MAX_PATTERN_CHARS = 200
_MAX_INPUT_CHARS = 4000
_MAX_SHOWN = 20


def regex_extract(argument: str | None = None) -> str:
    """List the text each match of a regular expression covers, once, in order."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot search: give a pattern and some text"
    if not argument or not argument.strip():
        return "No text given. Give a pattern and the text to search."
    parts = argument.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        return "Give a pattern and then the text to search, separated by a space."
    pattern, text = parts[0], parts[1].strip()
    if len(pattern) > _MAX_PATTERN_CHARS:
        return f"Pattern too long (limit {_MAX_PATTERN_CHARS} characters)"
    if len(text) > _MAX_INPUT_CHARS:
        return f"Input too long (limit {_MAX_INPUT_CHARS} characters)"
    try:
        compiled = re.compile(pattern)
    except re.error as exc:
        return f"Invalid pattern: {exc}"
    matches = _unique(match.group(0) for match in compiled.finditer(text))
    if not matches:
        return "No matches found."
    shown = ", ".join(matches[:_MAX_SHOWN])
    hidden = len(matches) - _MAX_SHOWN
    if hidden > 0:
        shown = f"{shown} ... and {hidden} more"
    return f"{len(matches)} matches: {shown}"


def _unique(values) -> list[str]:
    """Keep the first sighting of each match, in the order they appeared."""
    seen = set()
    kept = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        kept.append(value)
    return kept
