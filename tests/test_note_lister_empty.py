"""list_notes when there is nothing to list."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.tools import note_writer
from app.tools.note_lister import list_notes


class NoteListerEmptyTests(unittest.TestCase):
    def test_missing_folder_is_not_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(note_writer, "NOTES_DIR", Path(tmp) / "notes"):
                self.assertIn("No notes saved yet", list_notes())

    def test_empty_folder_says_no_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "notes"
            folder.mkdir()
            with patch.object(note_writer, "NOTES_DIR", folder):
                self.assertIn("No notes saved yet", list_notes())

    def test_argument_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(note_writer, "NOTES_DIR", Path(tmp) / "notes"):
                self.assertEqual(list_notes("../.."), list_notes())


if __name__ == "__main__":
    unittest.main()
