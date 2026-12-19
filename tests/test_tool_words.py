"""The tool-count sentence is spelled from the registry, so test the spelling."""
import unittest

from app.agent.tool_chat import TOOL_PROMPT
from app.agent.tool_words import number_word
from app.tools.registry import TOOLS


class NumberWordTests(unittest.TestCase):
    def test_small_numbers(self):
        self.assertEqual(number_word(0), "zero")
        self.assertEqual(number_word(7), "seven")
        self.assertEqual(number_word(13), "thirteen")

    def test_tens_and_compounds(self):
        self.assertEqual(number_word(20), "twenty")
        self.assertEqual(number_word(26), "twenty-six")
        self.assertEqual(number_word(99), "ninety-nine")

    def test_hundreds(self):
        self.assertEqual(number_word(100), "one hundred")
        self.assertEqual(number_word(101), "one hundred and one")
        self.assertEqual(number_word(999), "nine hundred and ninety-nine")

    def test_out_of_range_and_wrong_type_are_refused(self):
        with self.assertRaises(ValueError):
            number_word(1000)
        with self.assertRaises(ValueError):
            number_word(-1)
        with self.assertRaises(TypeError):
            number_word("26")
        with self.assertRaises(TypeError):
            number_word(True)

    def test_prompt_count_comes_from_the_registry(self):
        self.assertIn(f"You have {number_word(len(TOOLS))} tools", TOOL_PROMPT)


if __name__ == "__main__":
    unittest.main()
