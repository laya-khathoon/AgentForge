"""Offline tests for the save_note tool, using a temporary notes folder."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.tools import note_writer
from app.tools.note_writer import MAX_TEXT_CHARS, save_note


class NoteWriterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.notes = Path(self.tmp.name) / "notes"
        patcher = patch.object(note_writer, "NOTES_DIR", self.notes)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_saves_a_new_note(self):
        result = save_note("ideas.md: finish phase 4")
        self.assertEqual(result, "Saved notes/ideas.md (14 characters)")
        self.assertEqual((self.notes / "ideas.md").read_text(), "finish phase 4\n")

    def test_text_may_contain_colons(self):
        save_note("todo.txt: buy milk: 2 litres")
        self.assertEqual((self.notes / "todo.txt").read_text(), "buy milk: 2 litres\n")

    def test_never_overwrites(self):
        save_note("a.md: first")
        self.assertIn("already exists", save_note("a.md: second"))
        self.assertEqual((self.notes / "a.md").read_text(), "first\n")

    def test_refuses_paths_and_bad_names(self):
        for bad in ("../x.md: hi", "sub/x.md: hi", "/etc/x.md: hi", ".hidden.md: hi",
                    "x.py: hi", "x: hi", "a b.md: hi", ".md: hi"):
            with self.subTest(bad=bad):
                self.assertIn("Note names", save_note(bad))
        self.assertFalse(self.notes.exists())

    def test_refuses_empty_missing_and_oversized_input(self):
        self.assertIn("form", save_note(None))
        self.assertIn("form", save_note(""))
        self.assertIn("form", save_note("no colon here"))
        self.assertIn("empty", save_note("a.md:   "))
        self.assertIn("too long", save_note("a.md: " + "x" * (MAX_TEXT_CHARS + 1)))
        self.assertFalse(self.notes.exists())

    def test_non_text_argument_is_refused(self):
        self.assertIn("Cannot save", save_note(42))


if __name__ == "__main__":
    unittest.main()
