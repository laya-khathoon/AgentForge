"""Twenty-second AgentForge tool: sort the lines of a text, dropping repeats.

Argument format: any text with one item per line. Blank lines and exact
duplicates are dropped, so a pasted list comes back tidy.
"""

from __future__ import annotations

_MAX_INPUT_CHARS = 4000
_MAX_LINES = 40


def sort_lines(argument: str | None = None) -> str:
    """Sort lines alphabetically (ignoring case) and remove blank lines and duplicates."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot sort: give some lines of text"
    if not argument or not argument.strip():
        return "No text given. Paste the lines you want sorted."
    if len(argument) > _MAX_INPUT_CHARS:
        return f"Input too long (limit {_MAX_INPUT_CHARS} characters)"
    lines = argument.splitlines()
    blanks = sum(1 for line in lines if not line.strip())
    kept = []
    seen = set()
    duplicates = 0
    for line in lines:
        text = line.strip()
        if not text:
            continue
        if text in seen:
            duplicates += 1
            continue
        seen.add(text)
        kept.append(text)
    if not kept:
        return "Nothing to sort: every line was blank."
    kept.sort(key=lambda line: (line.lower(), line))
    body = "\n".join(kept[:_MAX_LINES])
    if len(kept) > _MAX_LINES:
        body += f"\n... and {len(kept) - _MAX_LINES} more"
    return f"{_summary(len(lines), len(kept), duplicates, blanks)}\n{body}"


def _summary(read: int, kept: int, duplicates: int, blanks: int) -> str:
    """Say what was read and what was left out, with honest singulars."""
    parts = [f"Read {read} line{_s(read)}", f"kept {kept}"]
    if duplicates:
        parts.append(f"dropped {duplicates} duplicate{_s(duplicates)}")
    if blanks:
        parts.append(f"dropped {blanks} blank line{_s(blanks)}")
    return ", ".join(parts) + "."


def _s(count: int) -> str:
    """Plural marker for a count."""
    return "" if count == 1 else "s"
