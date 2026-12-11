"""Fourteenth AgentForge tool: turn a title into a URL-friendly slug.

Argument format: any short text, for example `Hello, World!`.
"""

from __future__ import annotations
import re
import unicodedata

_MAX_INPUT_CHARS = 200
_MAX_SLUG_CHARS = 60


def slugify(argument: str | None = None) -> str:
    """Lowercase the text and join its words with single hyphens."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot make a slug: give some text"
    if not argument or not argument.strip():
        return "No text given. Try something like: Hello, World!"
    if len(argument) > _MAX_INPUT_CHARS:
        return f"Input too long (limit {_MAX_INPUT_CHARS} characters)"
    text = _fold_accents(argument).lower()
    slug = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if not slug:
        return "Nothing left to make a slug from (only symbols?)"
    return f"Slug: {_shorten(slug)}"


def _fold_accents(text: str) -> str:
    """Turn letters like e-acute into plain e; drop what has no plain form."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def _shorten(slug: str) -> str:
    """Keep at most _MAX_SLUG_CHARS characters, cutting at a hyphen if possible."""
    if len(slug) <= _MAX_SLUG_CHARS:
        return slug
    cut = slug[:_MAX_SLUG_CHARS]
    if slug[_MAX_SLUG_CHARS] != "-" and "-" in cut:
        cut = cut.rsplit("-", 1)[0]
    return cut.strip("-")
