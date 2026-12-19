"""Spell out the number of tools for the prompt and for the tests.

The prompt tells the model how many tools it has. Keeping the spelling in one
place means a new tool only has to be registered: the sentence, the README
count and the tests all read the number from the registry.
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


def number_word(value: int) -> str:
    """Return a whole number from 0 to 999 written in words.

    Anything outside that range, or a non-integer, is refused: the prompt only
    ever needs the tool count, and a wrong spelling would be worse than an
    error that shows up in the tests.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("number_word needs a whole number")
    if value < 0 or value > 999:
        raise ValueError("number_word handles 0 to 999")
    if value < 20:
        return _ONES[value]
    if value < 100:
        tens, ones = divmod(value, 10)
        return _TENS[tens] if ones == 0 else f"{_TENS[tens]}-{_ONES[ones]}"
    hundreds, rest = divmod(value, 100)
    head = f"{_ONES[hundreds]} hundred"
    return head if rest == 0 else f"{head} and {number_word(rest)}"
