"""percent_change used through the parser and through the chat loop."""
import unittest
from unittest.mock import Mock

from app.agent.parser import parse_tool_request
from app.agent.tool_chat import TOOL_PROMPT, answer_with_tools
from app.tools.registry import TOOLS, run_tool


class PercentChangeChatTests(unittest.TestCase):
    def test_prompt_mentions_the_tool(self):
        self.assertIn("percent_change", TOOL_PROMPT)
        words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
                 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen",
                 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 21: "twenty-one", 22: "twenty-two", 23: "twenty-three", 24: "twenty-four", 25: "twenty-five", 26: "twenty-six"}
        self.assertIn(f"{words[len(TOOLS)]} tools", TOOL_PROMPT)

    def test_request_is_parsed_and_run(self):
        name, argument = parse_tool_request("TOOL: percent_change 80 to 100")
        self.assertEqual(run_tool(name, argument), "25% increase (from 80 to 100)")

    def test_chat_feeds_the_result_back(self):
        chat_fn = Mock(side_effect=["TOOL: percent_change 50 to 75", "Up by half."])
        reply = answer_with_tools(chat_fn, [{"role": "user", "content": "growth?"}], "m")
        self.assertEqual(reply, "Up by half.")
        self.assertIn("50% increase", chat_fn.call_args_list[1][0][0][-1]["content"])


if __name__ == "__main__":
    unittest.main()
