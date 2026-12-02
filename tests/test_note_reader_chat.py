"""read_note through the registry and the chat loop."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from app.agent.parser import parse_tool_request
from app.agent.tool_chat import TOOL_PROMPT, answer_with_tools
from app.tools import note_writer
from app.tools.registry import TOOLS, WRITE_TOOLS, run_tool


class NoteReaderChatTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patcher = patch.object(note_writer, "NOTES_DIR", Path(self.tmp.name) / "notes")
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_registered_and_read_only(self):
        self.assertIn("read_note", TOOLS)
        self.assertNotIn("read_note", WRITE_TOOLS)

    def test_prompt_mentions_the_tool(self):
        self.assertIn("read_note", TOOL_PROMPT)

    def test_request_is_parsed_and_run(self):
        note_writer.save_note("ideas.md: finish phase 4")
        name, argument = parse_tool_request("TOOL: read_note ideas.md")
        self.assertEqual(run_tool(name, argument), "finish phase 4")

    def test_chat_loop_uses_the_tool_without_approval(self):
        note_writer.save_note("ideas.md: finish phase 4")
        replies = iter(["TOOL: read_note ideas.md", "Your note says: finish phase 4."])
        chat_fn = Mock(side_effect=lambda messages, model: next(replies))
        approve = Mock(return_value=False)
        answer = answer_with_tools(chat_fn, [{"role": "user", "content": "what does ideas.md say?"}],
                                   model="test", approve=approve)
        self.assertEqual(answer, "Your note says: finish phase 4.")
        approve.assert_not_called()


if __name__ == "__main__":
    unittest.main()
