"""base_convert used through the parser and through the chat loop."""
import unittest
from unittest.mock import Mock

from app.agent.parser import parse_tool_request
from app.agent.tool_chat import TOOL_PROMPT, answer_with_tools
from app.tools.registry import TOOLS, run_tool


class BaseConvertChatTests(unittest.TestCase):
    def test_tool_is_registered(self):
        self.assertIn("base_convert", TOOLS)

    def test_prompt_mentions_the_tool(self):
        self.assertIn("base_convert", TOOL_PROMPT)

    def test_request_is_parsed_and_run(self):
        name, argument = parse_tool_request("TOOL: base_convert 255 to hex")
        self.assertEqual(run_tool(name, argument), "255 is 0xff in base 16")

    def test_chat_feeds_the_result_back(self):
        chat_fn = Mock(side_effect=["TOOL: base_convert 10 to binary", "It is 0b1010."])
        reply = answer_with_tools(chat_fn, [{"role": "user", "content": "10 in binary?"}], "m")
        self.assertEqual(reply, "It is 0b1010.")
        self.assertIn("0b1010", chat_fn.call_args_list[1][0][0][-1]["content"])


if __name__ == "__main__":
    unittest.main()
