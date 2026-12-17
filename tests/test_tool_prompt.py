"""Offline test: the model is told about every registered tool."""
import unittest

from app.agent.tool_chat import TOOL_PROMPT
from app.tools.registry import TOOLS


class ToolPromptTests(unittest.TestCase):
    def test_prompt_names_every_registered_tool(self):
        for name in TOOLS:
            with self.subTest(tool=name):
                self.assertIn(name, TOOL_PROMPT)

    def test_prompt_tool_count_matches_registry(self):
        words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
                 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen",
                 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty", 21: "twenty-one", 22: "twenty-two", 23: "twenty-three", 24: "twenty-four", 25: "twenty-five", 26: "twenty-six"}
        self.assertIn(f"You have {words[len(TOOLS)]} tools", TOOL_PROMPT)


if __name__ == "__main__":
    unittest.main()
