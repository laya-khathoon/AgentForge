"""stats used through the parser and through the chat loop."""
import unittest
from unittest.mock import Mock

from app.agent.parser import parse_tool_request
from app.agent.tool_chat import TOOL_PROMPT, answer_with_tools
from app.tools.registry import TOOLS, run_tool


class StatsChatTests(unittest.TestCase):
    def test_tool_is_registered(self):
        self.assertIn("stats", TOOLS)

    def test_prompt_mentions_the_tool(self):
        self.assertIn("stats", TOOL_PROMPT)

    def test_request_is_parsed_and_run(self):
        name, argument = parse_tool_request("TOOL: stats 2, 4, 6")
        self.assertEqual(
            run_tool(name, argument),
            "count 3, sum 12, mean 4, median 4, min 2, max 6")

    def test_chat_feeds_the_result_back(self):
        chat_fn = Mock(side_effect=["TOOL: stats 10 20 30", "The average is 20."])
        reply = answer_with_tools(chat_fn, [{"role": "user", "content": "average?"}], "m")
        self.assertEqual(reply, "The average is 20.")
        self.assertIn("mean 20", chat_fn.call_args_list[1][0][0][-1]["content"])


if __name__ == "__main__":
    unittest.main()
