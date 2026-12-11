"""Fifteenth AgentForge tool: a fingerprint (hash) of a text.

Argument format: the text itself, for example `hello world`. Only `hashlib`
is used; nothing is evaluated and the text never leaves the machine.
"""

from __future__ import annotations

import hashlib

_MAX_CHARS = 5000


def hash_text(argument: str | None = None) -> str:
    """Return the SHA-256 fingerprint of the text, with its length."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot hash: give the text to hash"
    if not argument or not argument.strip():
        return "Nothing to hash. Give the text after the tool name."
    if len(argument) > _MAX_CHARS:
        return f"Text too long (limit {_MAX_CHARS} characters)"
    digest = hashlib.sha256(argument.encode("utf-8")).hexdigest()
    return (f"SHA-256: {digest}\n"
            f"Length: {len(argument)} characters")
