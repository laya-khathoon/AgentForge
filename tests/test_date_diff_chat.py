"""Offline test: the chat loop can use date_diff and feed the result back."""
import unittest
from unittest.mock import Mock

from app.agent.tool_chat import TOOL_PROMPT
from app.agent.tool_chat import answer_with_tools
from app.tools.registry import TOOLS


class DateDiffChatTests(unittest.TestCase):
    def test_prompt_mentions_the_tool(self):
        self.assertIn("date_diff", TOOL_PROMPT)
        words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
                 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen",
                 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 21: "twenty-one", 22: "twenty-two", 23: "twenty-three", 24: "twenty-four", 25: "twenty-five", 26: "twenty-six"}
        self.assertIn(f"{words[len(TOOLS)]} tools", TOOL_PROMPT)

    def test_chat_runs_the_tool_and_returns_the_final_reply(self):
        chat_fn = Mock(side_effect=["TOOL: date_diff 2026-01-01 to 2026-01-08", "One week later."])
        reply = answer_with_tools(chat_fn, [{"role": "user", "content": "gap?"}], "m")
        self.assertEqual(reply, "One week later.")
        second_call_messages = chat_fn.call_args_list[1][0][0]
        self.assertIn("7 days (1 week)", second_call_messages[-1]["content"])


if __name__ == "__main__":
    unittest.main()
