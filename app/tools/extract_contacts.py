"""Twenty-first AgentForge tool: pull email addresses and web links out of a text.

Argument format: any block of text, for example `write to a@b.com or see
https://example.com`. Nothing is fetched; the text is only scanned.
"""

from __future__ import annotations
import re

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
_URL = re.compile(r"https?://[^\s<>\"']+")
_TRAILING_PUNCTUATION = ".,;:!?)]}'\""
_MAX_INPUT_CHARS = 4000
_MAX_SHOWN = 10


def extract_contacts(argument: str | None = None) -> str:
    """List the email addresses and links a text contains, each once, in order."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot scan: give some text to read"
    if not argument or not argument.strip():
        return "No text given. Paste the text you want scanned."
    if len(argument) > _MAX_INPUT_CHARS:
        return f"Input too long (limit {_MAX_INPUT_CHARS} characters)"
    emails = _unique(_EMAIL.findall(argument))
    links = _unique(_clean_link(match) for match in _URL.findall(argument))
    if not emails and not links:
        return "No email addresses or links found."
    lines = []
    if emails:
        lines.append(f"Emails ({len(emails)}): {_listed(emails)}")
    if links:
        lines.append(f"Links ({len(links)}): {_listed(links)}")
    return "\n".join(lines)


def _unique(values) -> list[str]:
    """Keep the first sighting of each value, in the order they appeared."""
    seen = set()
    kept = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        kept.append(value)
    return kept


def _clean_link(link: str) -> str:
    """Drop a full stop or bracket that the sentence put after the link."""
    return link.rstrip(_TRAILING_PUNCTUATION)


def _listed(values: list[str]) -> str:
    """Show up to _MAX_SHOWN values and say how many were left out."""
    shown = ", ".join(values[:_MAX_SHOWN])
    hidden = len(values) - _MAX_SHOWN
    if hidden > 0:
        return f"{shown} ... and {hidden} more"
    return shown
