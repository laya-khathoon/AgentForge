"""Seventeenth AgentForge tool: the words a text repeats most.

Argument is some text. Words are lowercased, punctuation around them is
dropped, and words shorter than three letters are skipped so the answer shows
the words that carry meaning. Only the standard library is used.
"""

from __future__ import annotations

import re
from collections import Counter

_MAX_CHARS = 20000
_TOP_WORDS = 5
_MIN_WORD_LENGTH = 3
_WORD = re.compile(r"[a-z0-9']+")


def _words(text: str) -> list[str]:
    """Return the words of the text, lowercased, keeping inner apostrophes."""
    return _WORD.findall(text.lower())


def word_frequency(argument: str | None = None) -> str:
    """Return the most repeated words of `argument` as one line of text."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot count words: give some text"
    if not argument or not argument.strip():
        return "Nothing to count. Give some text after the tool name."
    if len(argument) > _MAX_CHARS:
        return f"Cannot count: text is too long (maximum {_MAX_CHARS} characters)"
    words = [word for word in _words(argument) if len(word) >= _MIN_WORD_LENGTH]
    if not words:
        return f"No words of {_MIN_WORD_LENGTH} letters or more to count"
    counts = Counter(words)
    top = counts.most_common(_TOP_WORDS)
    listed = ", ".join(f"{word} {count}" for word, count in top)
    return f"Most repeated words ({len(counts)} different): {listed}"
