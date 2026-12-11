"""Eleventh AgentForge tool: simple statistics for a list of numbers.

Argument format: numbers separated by commas or spaces, for example
`4, 8, 15, 16`. Only float parsing is used, nothing is evaluated.
"""

from __future__ import annotations

_MAX_CHARS = 500
_MAX_NUMBERS = 100


def _parse_numbers(text: str) -> list[float]:
    """Return a list of finite floats from comma or space separated text."""
    values = []
    for piece in text.replace(",", " ").split():
        value = float(piece)
        if value != value or value in (float("inf"), float("-inf")):
            raise ValueError("not a finite number")
        values.append(value)
    return values


def _mean(values: list[float]) -> float:
    """Average of a non-empty list."""
    return sum(values) / len(values)


def _median(values: list[float]) -> float:
    """Middle value of a non-empty list (average of the two middle ones if even)."""
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def _show(value: float) -> str:
    """Show whole numbers without a trailing .0 and round others to 4 places."""
    if value == int(value):
        return str(int(value))
    return f"{round(value, 4):g}"


def stats(argument: str | None = None) -> str:
    """Return count, sum, mean, median, min and max for a list of numbers."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot compute: give text like '4, 8, 15, 16'"
    if not argument or not argument.strip():
        return "No numbers given. Try something like: 4, 8, 15, 16"
    if len(argument) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    try:
        values = _parse_numbers(argument)
    except ValueError:
        return "All values must be ordinary numbers, for example: 4, 8, 15, 16"
    if len(values) > _MAX_NUMBERS:
        return f"Too many numbers (limit {_MAX_NUMBERS})"
    return (f"count {len(values)}, sum {_show(sum(values))}, "
            f"mean {_show(_mean(values))}, median {_show(_median(values))}, "
            f"min {_show(min(values))}, max {_show(max(values))}")
