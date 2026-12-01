"""Ninth AgentForge tool: list the notes saved in the `notes/` folder.

Read-only. It takes no argument and only shows names and sizes of `.md` and
`.txt` files directly inside `notes/`. It never opens a note and never leaves
that folder.
"""
from pathlib import Path

from app.tools import note_writer

MAX_LISTED = 50
_SUFFIXES = (".md", ".txt")


def _note_files(folder):
    """Return the note files directly inside folder, sorted by name."""
    if not folder.is_dir():
        return []
    return sorted(
        item for item in folder.iterdir()
        if item.is_file() and item.suffix in _SUFFIXES
    )
