"""Seventh AgentForge tool: percentage change between two numbers.

Argument format: `<old> to <new>`, for example `80 to 100`. Only float
parsing is used, nothing is evaluated.
"""

from __future__ import annotations

_MAX_CHARS = 100


def _parse_number(text: str) -> float:
    """Return a finite float for the text, or raise ValueError."""
    value = float(text.strip())
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError("not a finite number")
    return value


def _change(old: float, new: float) -> float:
    """Percentage change from old to new. The old value must not be zero."""
    return (new - old) / abs(old) * 100


def _format_number(value: float) -> str:
    """Show whole numbers without a trailing .0."""
    if value == int(value):
        return str(int(value))
    return f"{value:g}"


def percent_change(argument: str | None = None) -> str:
    """Return the percentage change for `<old> to <new>` as text."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot compare: give text like '80 to 100'"
    if not argument or not argument.strip():
        return "Nothing to compare. Give something like: 80 to 100"
    if len(argument) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    pieces = argument.lower().split(" to ")
    if len(pieces) != 2:
        return "Please use the form: 80 to 100"
    try:
        old = _parse_number(pieces[0])
        new = _parse_number(pieces[1])
    except ValueError:
        return "Both values must be ordinary numbers, for example: 80 to 100"
    if old == 0:
        return "Cannot compute a percentage change from zero"
    change = _change(old, new)
    if change == 0:
        return f"No change ({_format_number(old)} to {_format_number(new)})"
    direction = "increase" if change > 0 else "decrease"
    return (f"{abs(round(change, 2)):g}% {direction} "
            f"(from {_format_number(old)} to {_format_number(new)})")
