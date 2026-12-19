"""Twenty-ninth AgentForge tool: convert a date and time between time zones.

Argument format: `<date> <time> in <zone> to <zone>`, for example
`2026-12-19 21:57 in Asia/Kolkata to UTC`. `now` may stand in for the date and
time. Zones are IANA names such as Asia/Kolkata or America/New_York; UTC is
accepted too. Only the standard library is used, so daylight-saving rules come
from the zone database on the machine.
"""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

_MAX_CHARS = 120
_TIME_FORMATS = ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%H:%M")


def _zone(name: str):
    """Return the zone for a name, or None when the name is not known."""
    cleaned = name.strip()
    if not cleaned:
        return None
    if cleaned.upper() in ("UTC", "GMT"):
        return ZoneInfo("UTC")
    try:
        return ZoneInfo(cleaned)
    except (ZoneInfoNotFoundError, ValueError):
        return None


def _offset_label(moment: datetime) -> str:
    """Return the zone's offset at that moment, written like UTC+05:30."""
    total = int(moment.utcoffset().total_seconds())
    sign = "+" if total >= 0 else "-"
    hours, remainder = divmod(abs(total), 3600)
    minutes = remainder // 60
    return f"UTC{sign}{hours:02d}:{minutes:02d}"


def _read_moment(text: str, source):
    """Return the moment in the source zone, or a sentence explaining why not."""
    lowered = text.strip().lower()
    if lowered == "now":
        return datetime.now(tz=source)
    for pattern in _TIME_FORMATS:
        try:
            parsed = datetime.strptime(text.strip(), pattern)
        except ValueError:
            continue
        if pattern == "%H:%M":
            today = datetime.now(tz=source).date()
            parsed = datetime.combine(today, parsed.time())
        return parsed.replace(tzinfo=source)
    return ("Give the moment as YYYY-MM-DD HH:MM, YYYY-MM-DD, HH:MM or now, "
            "for example: 2026-12-19 21:57 in Asia/Kolkata to UTC")


def timezone_convert(argument: str | None = None) -> str:
    """Return the same moment written in the target zone."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot convert times: give text like '2026-12-19 21:57 in Asia/Kolkata to UTC'"
    if not argument or not argument.strip():
        return "Nothing to convert. Give something like: 2026-12-19 21:57 in Asia/Kolkata to UTC"
    if len(argument) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    moment_text, separator, target_text = argument.rpartition(" to ")
    if not separator:
        return "Please use the form: 2026-12-19 21:57 in Asia/Kolkata to UTC"
    time_text, separator, source_text = moment_text.rpartition(" in ")
    if not separator:
        return "Please name the starting zone: 2026-12-19 21:57 in Asia/Kolkata to UTC"
    source = _zone(source_text)
    if source is None:
        return f"Unknown time zone '{source_text.strip()}'. Use names like Asia/Kolkata or UTC"
    target = _zone(target_text)
    if target is None:
        return f"Unknown time zone '{target_text.strip()}'. Use names like America/New_York or UTC"
    moment = _read_moment(time_text, source)
    if isinstance(moment, str):
        return moment
    converted = moment.astimezone(target)
    day_note = ""
    if converted.date() > moment.date():
        day_note = " (the next day)"
    elif converted.date() < moment.date():
        day_note = " (the previous day)"
    return (f"{moment.strftime('%Y-%m-%d %H:%M')} {source_text.strip()} is "
            f"{converted.strftime('%Y-%m-%d %H:%M')} {target_text.strip()}{day_note}, "
            f"a {converted.strftime('%A')}. "
            f"{source_text.strip()} is {_offset_label(moment)}, "
            f"{target_text.strip()} is {_offset_label(converted)}")
