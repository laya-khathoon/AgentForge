"""Thirty-first AgentForge tool: what weekday a date falls on, and where it sits.

Argument format: a date written as YYYY-MM-DD, or `today`. The answer gives the
weekday, the day of the year, the ISO week and how many days are left in the
year, all from the standard library.
"""

from __future__ import annotations

from datetime import date, timedelta

_MAX_CHARS = 40


def _read(argument: str) -> date | str:
    """Return the date, or a sentence explaining why it could not be read."""
    text = argument.strip().lower()
    if text == "today":
        return date.today()
    try:
        return date.fromisoformat(text)
    except ValueError:
        return "Give the date as YYYY-MM-DD, for example 2026-12-19, or say today"


def weekday_of_date(argument: str | None = None) -> str:
    """Return the weekday and calendar position of a date."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot read a date: give one like 2026-12-19"
    if not argument or not argument.strip():
        return "No date given. Try something like: 2026-12-19"
    if len(argument) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    moment = _read(argument)
    if isinstance(moment, str):
        return moment
    week = moment.isocalendar().week
    day_of_year = moment.timetuple().tm_yday
    days_left = (date(moment.year, 12, 31) - moment).days
    tomorrow = moment + timedelta(days=1)
    return (f"{moment.isoformat()} is a {moment.strftime('%A')}: "
            f"day {day_of_year} of {moment.year}, week {week} of {moment.year}, "
            f"and {days_left} day{'s' if days_left != 1 else ''} left in the year. "
            f"The next day is a {tomorrow.strftime('%A')}")
