"""Thirty-third AgentForge tool: write a whole number out in English words.

Argument format: a whole number, for example `1234` or `-42`. Handles anything
from a trillion down to a trillion up, which covers money amounts, counts and
IDs a person would read aloud.
"""

from __future__ import annotations

_ONES = (
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
    "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
    "sixteen", "seventeen", "eighteen", "nineteen",
)
_TENS = (
    "", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy",
    "eighty", "ninety",
)
_SCALES = (
    (10 ** 12, "trillion"),
    (10 ** 9, "billion"),
    (10 ** 6, "million"),
    (1000, "thousand"),
)

_MAX_ABS = 10 ** 15


def _below_thousand(value: int) -> str:
    """Return 1 to 999 in words, with 'and' before a final group under 100."""
    if value < 20:
        return _ONES[value]
    if value < 100:
        tens, ones = divmod(value, 10)
        return _TENS[tens] if ones == 0 else f"{_TENS[tens]}-{_ONES[ones]}"
    hundreds, rest = divmod(value, 100)
    head = f"{_ONES[hundreds]} hundred"
    return head if rest == 0 else f"{head} and {_below_thousand(rest)}"


def _words(value: int) -> str:
    """Return a positive number in words, largest scale first."""
    parts = []
    remainder = value
    for size, name in _SCALES:
        if remainder >= size:
            count, remainder = divmod(remainder, size)
            parts.append(f"{_below_thousand(count)} {name}")
    if remainder:
        parts.append(_below_thousand(remainder))
    return ", ".join(parts) if len(parts) > 1 else parts[0]


def number_to_words(argument: str | None = None) -> str:
    """Return the number written in words, or a sentence explaining a refusal."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot read a number: give a whole number like 1234"
    if not argument or not argument.strip():
        return "No number given. Try something like: 1234"
    text = argument.strip().replace(",", "").replace("_", "").replace(" ", "")
    negative = text.startswith("-")
    if negative:
        text = text[1:]
    if text.startswith("+"):
        text = text[1:]
    if not text.isdigit():
        return f"Not a whole number: {argument.strip()}"
    value = int(text)
    if value > _MAX_ABS:
        return f"Too large (limit {_MAX_ABS:,})"
    if value == 0:
        return "zero"
    words = _words(value)
    return f"minus {words}" if negative else words
