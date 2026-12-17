"""Twenty-fifth AgentForge tool: convert a phrase to another naming style.

Argument format: a style, then the text, for example `snake: Hello World`.
Styles: snake, kebab, camel and title.
"""

from __future__ import annotations
import re
import unicodedata

_MAX_INPUT_CHARS = 200
STYLES = ("snake", "kebab", "camel", "title")


def case_convert(argument: str | None = None) -> str:
    """Rewrite the text in the named style and say which style was used."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot convert the case: give a style and some text"
    if not argument or not argument.strip():
        return "No text given. Try something like: snake: Hello World"
    if len(argument) > _MAX_INPUT_CHARS:
        return f"Input too long (limit {_MAX_INPUT_CHARS} characters)"
    style, colon, text = argument.partition(":")
    style = style.strip().lower()
    if not colon:
        return "Give a style and the text, like: snake: Hello World"
    if style not in STYLES:
        return f"Unknown style: {style}. Try snake, kebab, camel or title"
    words = _words(text)
    if not words:
        return "Nothing left to convert (only symbols?)"
    return f"{style}: {_apply(style, words)}"


def _words(text: str) -> list[str]:
    """Split the text into lowercase words; accents are folded, symbols dropped."""
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return [word for word in re.split(r"[^A-Za-z0-9]+", plain.lower()) if word]


def _apply(style: str, words: list[str]) -> str:
    """Join the words the way the style asks for."""
    if style == "snake":
        return "_".join(words)
    if style == "kebab":
        return "-".join(words)
    if style == "camel":
        return words[0] + "".join(word.capitalize() for word in words[1:])
    return " ".join(word.capitalize() for word in words)
