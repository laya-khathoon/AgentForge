"""case_convert used through the parser and through the chat loop."""
import unittest
from unittest.mock import Mock

from app.agent.parser import parse_tool_request
from app.agent.tool_chat import TOOL_PROMPT, answer_with_tools
from app.tools.registry import TOOLS, run_tool


class CaseConvertChatTests(unittest.TestCase):
    def test_tool_is_registered(self):
        self.assertIn("case_convert", TOOLS)

    def test_prompt_mentions_the_tool(self):
        self.assertIn("case_convert", TOOL_PROMPT)

    def test_request_is_parsed_and_run(self):
        name, argument = parse_tool_request("TOOL: case_convert snake: Hello World")
        self.assertEqual(run_tool(name, argument), "snake: hello_world")

    def test_chat_feeds_the_result_back(self):
        chat_fn = Mock(side_effect=["TOOL: case_convert camel: user profile",
                                   "Use userProfile."])
        reply = answer_with_tools(
            chat_fn, [{"role": "user", "content": "camel case for user profile?"}], "m")
        self.assertEqual(reply, "Use userProfile.")
        self.assertIn("camel: userProfile",
                      chat_fn.call_args_list[1][0][0][-1]["content"])


if __name__ == "__main__":
    unittest.main()
