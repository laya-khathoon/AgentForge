"""What case_convert refuses, and the plain message it gives instead."""
import unittest

from app.tools.case_convert import case_convert


class CaseConvertErrorTests(unittest.TestCase):
    def test_an_unknown_style_is_named(self):
        self.assertEqual(case_convert("upper: hello"),
                         "Unknown style: upper. Try snake, kebab, camel or title")

    def test_a_missing_colon_asks_for_one(self):
        self.assertEqual(case_convert("snake hello"),
                         "Give a style and the text, like: snake: Hello World")

    def test_no_argument_asks_for_an_example(self):
        self.assertEqual(case_convert(None),
                         "No text given. Try something like: snake: Hello World")

    def test_whitespace_only_is_treated_as_no_text(self):
        self.assertIn("No text given", case_convert("   "))

    def test_text_over_the_limit_is_refused(self):
        self.assertEqual(case_convert("snake: " + "a" * 200),
                         "Input too long (limit 200 characters)")

    def test_only_symbols_leaves_nothing_to_convert(self):
        self.assertEqual(case_convert("kebab: ***"),
                         "Nothing left to convert (only symbols?)")

    def test_a_non_string_argument_is_refused(self):
        self.assertIn("Cannot convert the case", case_convert(42))


if __name__ == "__main__":
    unittest.main()
