"""list_notes only shows note files, and never more than the limit."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.tools import note_writer
from app.tools.note_lister import MAX_LISTED, list_notes


class NoteListerFilterTests(unittest.TestCase):
    def test_other_files_and_folders_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "notes"
            (folder / "sub").mkdir(parents=True)
            (folder / "sub" / "deep.md").write_text("x")
            (folder / "script.py").write_text("x")
            (folder / "ok.md").write_text("x")
            with patch.object(note_writer, "NOTES_DIR", folder):
                result = list_notes()
        self.assertIn("1 note(s)", result)
        self.assertIn("ok.md", result)
        self.assertNotIn("script.py", result)
        self.assertNotIn("deep.md", result)

    def test_list_is_capped(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "notes"
            folder.mkdir()
            for number in range(MAX_LISTED + 3):
                (folder / f"n{number:03d}.md").write_text("x")
            with patch.object(note_writer, "NOTES_DIR", folder):
                result = list_notes()
        self.assertIn(f"{MAX_LISTED + 3} note(s)", result)
        self.assertIn("...and 3 more", result)


if __name__ == "__main__":
    unittest.main()
