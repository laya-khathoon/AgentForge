"""Twenty-eighth AgentForge tool: drop repeated lines from a list.

Argument format: text with one item per line, for example a shopping list.
`sort_lines` sorts the lines and drops repeats; this tool keeps the order the
lines were given in and says what it dropped.
"""

from __future__ import annotations

from collections import Counter

_MAX_INPUT_CHARS = 20000
_MAX_LINES = 1000
_MAX_OUTPUT_CHARS = 4000
_MAX_REPEATED_NAMES = 10


def dedupe_lines(argument: str | None = None) -> str:
    """Return the lines in their original order with repeats dropped."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot drop repeats: give text with one item per line"
    if not argument or not argument.strip():
        return "Nothing given. Put one item on each line"
    if len(argument) > _MAX_INPUT_CHARS:
        return f"Input too long (limit {_MAX_INPUT_CHARS} characters)"
    lines = [line.strip() for line in argument.splitlines() if line.strip()]
    if not lines:
        return "Nothing given. Put one item on each line"
    if len(lines) > _MAX_LINES:
        return f"Too many lines (limit {_MAX_LINES})"
    counts = Counter(lines)
    kept = list(dict.fromkeys(lines))
    dropped = len(lines) - len(kept)
    if dropped == 0:
        head = f"All {len(kept)} lines are different"
    else:
        label = "repeat" if dropped == 1 else "repeats"
        head = f"Kept {len(kept)} of {len(lines)} lines ({dropped} {label} dropped)"
        repeats = [(text, count) for text, count in counts.most_common() if count > 1]
        shown = ", ".join(f"{text} x{count}" for text, count in repeats[:_MAX_REPEATED_NAMES])
        if len(repeats) > _MAX_REPEATED_NAMES:
            shown += f", and {len(repeats) - _MAX_REPEATED_NAMES} more"
        head += f". Repeated: {shown}"
    body = "\n".join(kept)
    if len(body) > _MAX_OUTPUT_CHARS:
        body = body[:_MAX_OUTPUT_CHARS] + "\n... (cut at the output limit)"
    return f"{head}:\n{body}"
