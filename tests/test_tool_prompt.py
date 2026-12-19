"""Offline test: the model is told about every registered tool."""
import unittest

from app.agent.tool_chat import TOOL_PROMPT
from app.agent.tool_words import number_word
from app.tools.registry import TOOLS


class ToolPromptTests(unittest.TestCase):
    def test_prompt_names_every_registered_tool(self):
        for name in TOOLS:
            with self.subTest(tool=name):
                self.assertIn(name, TOOL_PROMPT)

    def test_prompt_tool_count_matches_registry(self):
        self.assertIn(f"You have {number_word(len(TOOLS))} tools", TOOL_PROMPT)


if __name__ == "__main__":
    unittest.main()
