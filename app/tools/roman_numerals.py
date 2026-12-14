"""Twentieth AgentForge tool: convert between numbers and Roman numerals.

Argument format: a whole number, for example `1987`, or a Roman numeral, for
example `MCMLXXXVII`. Only the classic range 1 to 3999 is supported.
"""

from __future__ import annotations

_MAX_VALUE = 3999
_SYMBOL_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
_VALUE_SYMBOLS = (
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
)
_ROMAN_LETTERS = set(_SYMBOL_VALUES)


def roman_numerals(argument: str | None = None) -> str:
    """Turn a number into Roman numerals, or a Roman numeral back into a number."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot convert: give a number like 1987 or a numeral like MCMLXXXVII"
    text = (argument or "").strip()
    if not text:
        return "No input given. Try 1987 or MCMLXXXVII"
    if text.isdigit():
        return _number_to_roman(int(text))
    if set(text.upper()) <= _ROMAN_LETTERS:
        return _roman_to_number(text)
    return "Not a number or a Roman numeral. Try 1987 or MCMLXXXVII"


def _number_to_roman(value: int) -> str:
    """Write a number between 1 and 3999 in Roman numerals."""
    if value < 1 or value > _MAX_VALUE:
        return f"Number out of range (1 to {_MAX_VALUE})"
    return f"Roman: {_to_roman(value)}"


def _to_roman(value: int) -> str:
    """Build the numeral itself, so the same code checks a round trip."""
    remaining = value
    parts = []
    for amount, symbol in _VALUE_SYMBOLS:
        count, remaining = divmod(remaining, amount)
        parts.append(symbol * count)
    return "".join(parts)


def _roman_to_number(text: str) -> str:
    """Read a numeral from left to right, subtracting a smaller symbol before a bigger one."""
    numerals = text.upper()
    total = 0
    previous = 0
    for letter in reversed(numerals):
        value = _SYMBOL_VALUES[letter]
        if value < previous:
            total -= value
        else:
            total += value
            previous = value
    if total > _MAX_VALUE or _to_roman(total) != numerals:
        return f"Not a well-formed Roman numeral: {text}"
    return f"Number: {total}"
