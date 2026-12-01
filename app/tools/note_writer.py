"""Eighth AgentForge tool: save a short note file. The first tool that writes.

Argument format: `<name>.md: <text>` (or `.txt`), for example
`ideas.md: finish phase 4`. It can only create a new file inside the `notes/`
folder of the project. It never overwrites, never follows a path, and keeps
notes small. The chat asks the user to type yes before this tool runs.
"""
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
NOTES_DIR = PROJECT_ROOT / "notes"
MAX_TEXT_CHARS = 2000
_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,59}\.(md|txt)$")


def save_note(argument=None):
    """Create notes/<name> with the given text and return a short result."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot save: give text like 'ideas.md: finish phase 4'"
    if not argument or ":" not in argument:
        return "Please use the form: ideas.md: your note text"
    name, text = argument.split(":", 1)
    name = name.strip()
    text = text.strip()
    if not _NAME.match(name):
        return ("Note names may use letters, digits, - and _, "
                "and must end in .md or .txt (no folders)")
    if not text:
        return "The note is empty. Add some text after the colon"
    if len(text) > MAX_TEXT_CHARS:
        return f"Note too long (limit {MAX_TEXT_CHARS} characters)"
    NOTES_DIR.mkdir(exist_ok=True)
    target = NOTES_DIR / name
    if target.exists():
        return f"A note named {name} already exists. Pick another name"
    with open(target, "x", encoding="utf-8") as handle:
        handle.write(text + "\n")
    return f"Saved notes/{name} ({len(text)} characters)"
