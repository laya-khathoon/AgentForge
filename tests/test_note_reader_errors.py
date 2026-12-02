"""Refusals of the read_note tool."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.tools import note_writer
from app.tools.note_reader import read_note


class NoteReaderErrorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.notes = Path(self.tmp.name) / "notes"
        patcher = patch.object(note_writer, "NOTES_DIR", self.notes)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_missing_argument_is_explained(self):
        self.assertIn("Which note", read_note(""))
        self.assertIn("Which note", read_note(None))
        self.assertIn("Which note", read_note("   "))

    def test_non_text_is_refused(self):
        self.assertIn("Cannot read", read_note(42))

    def test_paths_and_folders_are_refused(self):
        self.assertIn("no folders", read_note("../README.md"))
        self.assertIn("no folders", read_note("notes/ideas.md"))
        self.assertIn("no folders", read_note("sub/ideas.md"))

    def test_odd_names_are_refused(self):
        self.assertIn("no folders", read_note("ideas"))
        self.assertIn("no folders", read_note("ideas.exe"))
        self.assertIn("no folders", read_note(".hidden.md"))

    def test_missing_note_suggests_list_notes(self):
        self.assertIn("list_notes", read_note("ghost.md"))

    def test_empty_note_says_so(self):
        self.notes.mkdir()
        (self.notes / "blank.md").write_text("")
        self.assertIn("empty", read_note("blank.md"))


if __name__ == "__main__":
    unittest.main()
