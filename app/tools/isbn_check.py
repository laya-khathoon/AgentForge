"""Thirty-fifth AgentForge tool: check whether a text is a valid ISBN.

Argument format: an ISBN-10 or ISBN-13, with or without hyphens and spaces, for
example `978-3-16-148410-0`. The answer names the checksum result, so a mistyped
number is caught before it goes into a book list.
"""

from __future__ import annotations

_MAX_CHARS = 40


def _digits(text: str) -> str:
    """Return the ISBN with hyphens and spaces removed, upper-cased."""
    return text.replace("-", "").replace(" ", "").replace("_", "").upper()


def isbn_check(argument: str | None = None) -> str:
    """Return whether the ISBN checksum holds, and which length was read."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot read an ISBN: give the number as text"
    if not argument or not argument.strip():
        return "No ISBN given. Try something like: 978-3-16-148410-0"
    if len(argument) > _MAX_CHARS:
        return f"Input too long (limit {_MAX_CHARS} characters)"
    text = _digits(argument.strip())

    if len(text) == 10:
        body, check = text[:9], text[9]
        if not body.isdigit() or not (check.isdigit() or check == "X"):
            return "An ISBN-10 is nine digits and then a digit or X"
        total = sum((10 - index) * int(digit) for index, digit in enumerate(body))
        total += 10 if check == "X" else int(check)
        if total % 11:
            return f"{argument.strip()} is not a valid ISBN-10: the checksum does not match"
        return f"{argument.strip()} is a valid ISBN-10 (checksum {check})"

    if len(text) == 13:
        if not text.isdigit():
            return "An ISBN-13 is thirteen digits"
        if not text.startswith(("978", "979")):
            return "An ISBN-13 starts with 978 or 979"
        total = sum((1 if index % 2 == 0 else 3) * int(digit)
                    for index, digit in enumerate(text[:12]))
        expected = (10 - total % 10) % 10
        if expected != int(text[12]):
            return (f"{argument.strip()} is not a valid ISBN-13: the check digit "
                    f"should be {expected}, not {text[12]}")
        return f"{argument.strip()} is a valid ISBN-13 (check digit {expected})"

    return (f"{len(text)} characters is neither an ISBN-10 nor an ISBN-13; "
            "give ten or thirteen digits")
