"""Refusals of the json_check tool."""
import unittest

from app.tools.json_check import json_check


class JsonCheckErrorTests(unittest.TestCase):
    def test_empty_input(self):
        self.assertIn("No JSON", json_check(""))
        self.assertIn("No JSON", json_check("   "))
        self.assertIn("No JSON", json_check(None))

    def test_non_text_input(self):
        self.assertIn("give JSON as text", json_check(42))

    def test_too_long_input(self):
        self.assertIn("too long", json_check("[" + "1," * 1500 + "1]"))

    def test_nan_and_infinity_are_not_valid_json(self):
        for text in ("NaN", "Infinity", "-Infinity", "[1, NaN]"):
            self.assertTrue(json_check(text).startswith("Invalid JSON"), text)


if __name__ == "__main__":
    unittest.main()
