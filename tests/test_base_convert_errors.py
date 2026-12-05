"""Refusals and limits of the base_convert tool."""
import unittest

from app.tools.base_convert import base_convert


class BaseConvertErrorTests(unittest.TestCase):
    def test_empty_input(self):
        self.assertIn("Nothing to convert", base_convert(""))
        self.assertIn("Nothing to convert", base_convert("   "))
        self.assertIn("Nothing to convert", base_convert(None))

    def test_not_text(self):
        self.assertIn("Cannot convert", base_convert(255))

    def test_words_are_refused(self):
        self.assertIn("whole number", base_convert("abc to hex"))

    def test_decimals_are_refused(self):
        self.assertIn("whole number", base_convert("2.5 to hex"))

    def test_digit_not_valid_in_base(self):
        self.assertIn("whole number", base_convert("0b102 to decimal"))

    def test_unknown_base(self):
        self.assertIn("Unknown base", base_convert("5 to base9"))

    def test_missing_to(self):
        self.assertIn("Please use the form", base_convert("255 hex"))

    def test_too_long_text(self):
        self.assertIn("too long", base_convert("1" * 101 + " to hex"))

    def test_too_many_digits(self):
        self.assertIn("whole number", base_convert("1" * 41 + " to hex"))

    def test_nothing_is_evaluated(self):
        self.assertIn("whole number", base_convert("__import__('os') to hex"))


if __name__ == "__main__":
    unittest.main()
