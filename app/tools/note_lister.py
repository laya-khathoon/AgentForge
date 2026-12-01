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


def list_notes(_argument=None):
    """Return one line per saved note, or a friendly message when there are none."""
    notes = _note_files(Path(note_writer.NOTES_DIR))
    if not notes:
        return "No notes saved yet (they are created in the notes/ folder)"
    lines = [f"notes/{item.name} ({item.stat().st_size} bytes)" for item in notes[:MAX_LISTED]]
    if len(notes) > MAX_LISTED:
        lines.append(f"...and {len(notes) - MAX_LISTED} more")
    return f"{len(notes)} note(s): " + "; ".join(lines)
