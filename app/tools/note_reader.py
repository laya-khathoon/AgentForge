"""Tenth AgentForge tool: read back one note saved in the `notes/` folder.

Argument format: just the note name, for example `ideas.md`. Read-only: it
only opens `.md` and `.txt` files directly inside `notes/`. It never follows
a path, never opens a folder, and caps how much text it returns.
"""
from pathlib import Path

from app.tools import note_writer
from app.tools.note_writer import _NAME

MAX_SHOWN_CHARS = 4000


def _read_text(target):
    """Return the note text, cut off at MAX_SHOWN_CHARS with a marker."""
    text = target.read_text(encoding="utf-8")
    if len(text) <= MAX_SHOWN_CHARS:
        return text
    return text[:MAX_SHOWN_CHARS] + f"\n... (showing the first {MAX_SHOWN_CHARS} characters)"
