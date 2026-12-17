"""list_notes used through the parser and through the chat loop, with no approval."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from app.agent.parser import parse_tool_request
from app.agent.tool_chat import TOOL_PROMPT
from app.agent.tool_chat import answer_with_tools
from app.tools.registry import TOOLS
from app.tools import note_writer


class NoteListerChatTests(unittest.TestCase):
    def test_prompt_mentions_the_tool(self):
        self.assertIn("list_notes", TOOL_PROMPT)
        words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
                 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen",
                 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 21: "twenty-one", 22: "twenty-two", 23: "twenty-three", 24: "twenty-four", 25: "twenty-five", 26: "twenty-six"}
        self.assertIn(f"{words[len(TOOLS)]} tools", TOOL_PROMPT)

    def test_request_without_argument_is_parsed(self):
        name, argument = parse_tool_request("TOOL: list_notes")
        self.assertEqual(name, "list_notes")

    def test_chat_runs_it_without_asking_for_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "notes"
            folder.mkdir()
            (folder / "ideas.md").write_text("finish phase 4\n")
            approve = Mock(return_value=False)
            chat_fn = Mock(side_effect=["TOOL: list_notes", "You have ideas.md."])
            with patch.object(note_writer, "NOTES_DIR", folder):
                reply = answer_with_tools(
                    chat_fn, [{"role": "user", "content": "what notes?"}], "m", approve=approve)
        self.assertEqual(reply, "You have ideas.md.")
        approve.assert_not_called()
        self.assertIn("notes/ideas.md", chat_fn.call_args_list[1][0][0][-1]["content"])


if __name__ == "__main__":
    unittest.main()
