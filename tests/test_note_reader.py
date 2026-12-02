"""Results of the read_note tool, using a temporary notes folder."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.tools import note_writer
from app.tools.note_reader import MAX_SHOWN_CHARS, read_note


class NoteReaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.notes = Path(self.tmp.name) / "notes"
        patcher = patch.object(note_writer, "NOTES_DIR", self.notes)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_reads_back_a_saved_note(self):
        note_writer.save_note("ideas.md: finish phase 4")
        self.assertEqual(read_note("ideas.md"), "finish phase 4")

    def test_reads_a_txt_note(self):
        self.notes.mkdir()
        (self.notes / "todo.txt").write_text("call the dentist\n")
        self.assertEqual(read_note("todo.txt"), "call the dentist")

    def test_surrounding_spaces_do_not_matter(self):
        note_writer.save_note("ideas.md: hello")
        self.assertEqual(read_note("  ideas.md  "), "hello")

    def test_long_notes_are_cut_with_a_marker(self):
        self.notes.mkdir()
        (self.notes / "big.md").write_text("x" * (MAX_SHOWN_CHARS + 50))
        result = read_note("big.md")
        self.assertTrue(result.startswith("x" * 100))
        self.assertIn("showing the first", result)
        self.assertLessEqual(len(result), MAX_SHOWN_CHARS + 60)


if __name__ == "__main__":
    unittest.main()
