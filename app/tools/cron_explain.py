"""Thirty-sixth AgentForge tool: say in words what a five-field cron line does.

Argument format: a standard five-field cron line, for example `30 3 * * 1`.
Each field is explained on its own, so the answer stays honest for the complex
lines: lists, ranges and steps are read as written instead of being guessed at.
"""

from __future__ import annotations

_MAX_CHARS = 120

_MONTHS = (
    "January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December",
)
_DAYS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")


def _number_word(name: str, value: str) -> str:
    """Return a month or weekday name for a number, or the number itself."""
    if not value.isdigit():
        return value
    table = _MONTHS if name == "month" else _DAYS
    number = int(value)
    if name == "month":
        return table[number - 1] if 1 <= number <= 12 else value
    return table[number % 7] if 0 <= number <= 7 else value


def _field(text: str, name: str) -> str:
    """Return one cron field in words."""
    if text == "*":
        label = "day of the week" if name == "weekday" else name
        return f"every {label}"
    if text.startswith("*/") and text[2:].isdigit():
        return f"every {text[2:]} {name}s"
    if "," in text:
        pieces = [_field(piece, name) for piece in text.split(",")]
        return " and ".join(pieces)
    if "-" in text:
        start, _, end = text.partition("-")
        if name in ("month", "weekday"):
            start = _number_word(name, start)
            end = _number_word(name, end)
        return f"{name}s {start} to {end}"
    if "/" in text:
        base, _, step = text.partition("/")
        return f"every {step} {name}s starting at {base}"
    if name in ("month", "weekday"):
        return _number_word(name, text)
    return f"{name} {text}"


def cron_explain(argument: str | None = None) -> str:
    """Return the cron line spelled out field by field."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot read a cron line: give the five fields as text"
    if not argument or not argument.strip():
        return "No cron line given. Try something like: 30 3 * * 1"
    if len(argument) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    fields = argument.split()
    if len(fields) != 5:
        return (f"A cron line has five fields, and this one has {len(fields)}; "
                "for example 30 3 * * 1")
    minute, hour, day, month, weekday = fields
    if (minute.isdigit() and hour.isdigit() and day == "*"
            and month == "*" and weekday == "*"):
        return f"Every day at {int(hour):02d}:{int(minute):02d}"
    parts = [
        _field(minute, "minute"),
        _field(hour, "hour"),
        _field(day, "day of the month"),
        _field(month, "month"),
        _field(weekday, "weekday"),
    ]
    return "This cron line runs: " + "; ".join(parts)
