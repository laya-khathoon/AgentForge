"""Fourteenth AgentForge tool: turn a title into a URL-friendly slug.

Argument format: any short text, for example `Hello, World!`.
"""
import re
import unicodedata


def slugify(argument=None):
    """Lowercase the text and join its words with single hyphens."""
    text = _fold_accents(argument).lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def _fold_accents(text):
    """Turn letters like e-acute into plain e; drop what has no plain form."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))
