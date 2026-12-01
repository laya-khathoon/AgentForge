"""Offline tests: the terminal chat asks before saving a note."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from app.main import run_chat
from app.tools import note_writer


class MainApprovalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.notes = Path(self.tmp.name) / "notes"
        patcher = patch.object(note_writer, "NOTES_DIR", self.notes)
        patcher.start()
        self.addCleanup(patcher.stop)

    def session(self, entries):
        output = []
        responder = Mock(side_effect=["TOOL: save_note a.md: hello", "Saved it."])
        run_chat("m", input_fn=Mock(side_effect=entries), output_fn=output.append,
                 chat_fn=responder)
        return output, responder

    def test_yes_saves_the_note(self):
        output, _ = self.session(["save a note", "yes", "/exit"])
        self.assertEqual((self.notes / "a.md").read_text(), "hello\n")
        self.assertTrue(any("wants to run 'save_note'" in line for line in output))

    def test_no_saves_nothing(self):
        output, responder = self.session(["save a note", "no", "/exit"])
        self.assertFalse(self.notes.exists())
        followup = responder.call_args_list[1].args[0][-1]["content"]
        self.assertIn("declined", followup)

    def test_empty_answer_saves_nothing(self):
        self.session(["save a note", "", "/exit"])
        self.assertFalse(self.notes.exists())


if __name__ == "__main__":
    unittest.main()
