"""Tenth AgentForge tool: read back one note saved in the `notes/` folder.

Argument format: just the note name, for example `ideas.md`. Read-only: it
only opens `.md` and `.txt` files directly inside `notes/`. It never follows
a path, never opens a folder, and caps how much text it returns.
"""
from pathlib import Path

from app.tools import note_writer
from app.tools.note_writer import _NAME

MAX_SHOWN_CHARS = 4000
