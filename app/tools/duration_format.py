"""Twenty-sixth AgentForge tool: read a number of seconds as hours, minutes and seconds.

Argument format: a whole number of seconds, for example `3725`.
"""

from __future__ import annotations

_MAX_SECONDS = 10 ** 9


def duration_format(argument: str | None = None) -> str:
    """Say how long that many seconds is, dropping the units that are zero."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot read a duration: give a whole number of seconds"
    if not argument or not argument.strip():
        return "No number given. Try something like: 3725"
    text = argument.strip().replace(",", "").replace("_", "")
    try:
        seconds = int(text)
    except ValueError:
        return f"Not a whole number of seconds: {argument.strip()}"
    if seconds < 0:
        return "Give a number of seconds that is zero or more"
    if seconds > _MAX_SECONDS:
        return f"Too long (limit {_MAX_SECONDS} seconds)"
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    parts = []
    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    if secs or not parts:
        parts.append(f"{secs}s")
    return "Duration: " + " ".join(parts)
