"""Offline tests for the list_notes tool, using a temporary notes folder."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.tools import note_lister, note_writer
from app.tools.note_lister import MAX_LISTED, list_notes


class NoteListerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.notes = Path(self.tmp.name) / "notes"
        patcher = patch.object(note_writer, "NOTES_DIR", self.notes)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_lists_names_and_sizes_in_order(self):
        self.notes.mkdir()
        (self.notes / "b.md").write_text("hello\n")
        (self.notes / "a.txt").write_text("hi\n")
        self.assertEqual(
            list_notes(),
            "2 note(s): notes/a.txt (3 bytes); notes/b.md (6 bytes)",
        )

    def test_saved_notes_show_up(self):
        note_writer.save_note("ideas.md: finish phase 4")
        self.assertIn("notes/ideas.md", list_notes())


if __name__ == "__main__":
    unittest.main()
