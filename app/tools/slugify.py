"""Fourteenth AgentForge tool: turn a title into a URL-friendly slug.

Argument format: any short text, for example `Hello, World!`.
"""
import re


def slugify(argument=None):
    """Lowercase the text and join its words with single hyphens."""
    text = argument.lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")
