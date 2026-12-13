"""Eighteenth AgentForge tool: add or subtract days from a date.

Argument format: `<date> plus <days>` or `<date> minus <days>` with the date
written as YYYY-MM-DD, for example `2026-12-13 plus 30`. Only the standard
library date arithmetic is used.
"""

from __future__ import annotations

from datetime import date, timedelta

_MAX_CHARS = 100
_MAX_DAYS = 36500


def _split(argument: str) -> tuple[str, str, int] | None:
    """Return the date text, the day text and the sign, or None."""
    text = argument.lower().strip()
    for operator, sign in ((" plus ", 1), (" minus ", -1)):
        if operator in text:
            start_text, day_text = text.split(operator, 1)
            return start_text.strip(), day_text.strip(), sign
    return None


def date_add(argument: str | None = None) -> str:
    """Return the date reached by adding or subtracting days, as text."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot add days: give text like '2026-12-13 plus 30'"
    if not argument or not argument.strip():
        return "Nothing to add. Give something like: 2026-12-13 plus 30"
    if len(argument) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    pieces = _split(argument)
    if pieces is None:
        return "Please use the form: 2026-12-13 plus 30"
    start_text, day_text, sign = pieces
    try:
        start = date.fromisoformat(start_text)
    except ValueError:
        return "Dates must be real calendar dates written as YYYY-MM-DD"
    day_pieces = day_text.split()
    if not day_pieces:
        return "Please give the number of days, for example: 2026-12-13 plus 30"
    try:
        days = int(day_pieces[0])
    except ValueError:
        return "Give the number of days as a whole number, for example: 2026-12-13 plus 30"
    if days < 0:
        return "Give the number of days without a sign, for example: 2026-12-13 minus 30"
    if days > _MAX_DAYS:
        return f"That is more days than this tool will add (limit {_MAX_DAYS})"
    result = start + timedelta(days=sign * days)
    operator = "plus" if sign > 0 else "minus"
    label = "day" if days == 1 else "days"
    return (f"{start.isoformat()} {operator} {days} {label} is "
            f"{result.isoformat()}, a {result.strftime('%A')}")
