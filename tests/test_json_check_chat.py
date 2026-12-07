"""json_check used through the parser and through the chat loop."""
import unittest
from unittest.mock import Mock

from app.agent.parser import parse_tool_request
from app.agent.tool_chat import TOOL_PROMPT, answer_with_tools
from app.tools.registry import TOOLS, run_tool


class JsonCheckChatTests(unittest.TestCase):
    def test_tool_is_registered(self):
        self.assertIn("json_check", TOOLS)

    def test_prompt_mentions_the_tool(self):
        self.assertIn("json_check", TOOL_PROMPT)

    def test_request_is_parsed_and_run(self):
        name, argument = parse_tool_request('TOOL: json_check {"a": 1}')
        self.assertEqual(run_tool(name, argument), "Valid JSON: object with keys: a")

    def test_chat_feeds_the_result_back(self):
        chat_fn = Mock(side_effect=["TOOL: json_check [1, 2]", "It is an array."])
        reply = answer_with_tools(chat_fn, [{"role": "user", "content": "is this json?"}], "m")
        self.assertEqual(reply, "It is an array.")
        self.assertIn("Valid JSON: array of 2 items", chat_fn.call_args_list[1][0][0][-1]["content"])


if __name__ == "__main__":
    unittest.main()
