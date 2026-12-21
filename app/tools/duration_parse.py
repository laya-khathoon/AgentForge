"""Thirty-fourth AgentForge tool: read a written duration as a number of seconds.

Argument format: units written together, for example `1h30m`, `2d 4h` or `45s`.
The units are d (days), h (hours), m (minutes) and s (seconds). It is the
inverse of `duration_format`, so a person can check either direction.
"""

from __future__ import annotations

import re

_UNIT_SECONDS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
_MAX_SECONDS = 10 ** 9
_PATTERN = re.compile(r"(\d+)\s*([dhms])", re.IGNORECASE)


def duration_parse(argument: str | None = None) -> str:
    """Return the total seconds, or a sentence saying what could not be read."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot read a duration: write it like 1h30m"
    if not argument or not argument.strip():
        return "No duration given. Try something like: 1h30m"
    text = argument.strip().lower()
    if text.isdigit():
        return ("That is already a number of seconds. Write units instead, "
                "for example 1h30m")
    matches = _PATTERN.findall(text)
    if not matches:
        if any(character.isdigit() for character in text):
            return f"Could not read {argument.strip()!r}; the units are d, h, m and s"
        return f"No duration found in {argument.strip()!r}; write it like 1h30m"
    leftover = _PATTERN.sub("", text).replace(",", "").replace(" ", "")
    if leftover:
        return f"Could not read {leftover!r}; the units are d, h, m and s"
    seen = [unit for unit, _count in matches]
    if len(set(seen)) != len(seen):
        return "A unit appears twice; write each unit once, like 1h30m"
    total = sum(int(count) * _UNIT_SECONDS[unit] for count, unit in matches)
    if total == 0:
        return "That duration is zero seconds"
    if total > _MAX_SECONDS:
        return f"Too long (limit {_MAX_SECONDS} seconds)"
    parts = []
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60), ("s", 1)):
        count, total_rest = divmod(total, size)
        if count:
            parts.append(f"{count}{unit}")
        total = total_rest
    return f"{' '.join(parts)} is {sum(int(c) * _UNIT_SECONDS[u] for c, u in matches)} seconds"
