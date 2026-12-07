"""Results of the json_check tool."""
import unittest

from app.tools.json_check import json_check


class JsonCheckTests(unittest.TestCase):
    def test_object(self):
        self.assertEqual(json_check('{"a": 1}'), "Valid JSON: object with keys: a")

    def test_array(self):
        self.assertEqual(json_check("[1, 2, 3]"), "Valid JSON: array of 3 items")

    def test_scalars(self):
        self.assertEqual(json_check("42"), "Valid JSON: number")
        self.assertEqual(json_check("-1.5e3"), "Valid JSON: number")
        self.assertEqual(json_check('"hi"'), "Valid JSON: string")
        self.assertEqual(json_check("true"), "Valid JSON: boolean")
        self.assertEqual(json_check("null"), "Valid JSON: null")

    def test_invalid_json_reports_the_problem(self):
        result = json_check("{'a': 1}")
        self.assertTrue(result.startswith("Invalid JSON"))

    def test_trailing_comma_is_invalid(self):
        self.assertTrue(json_check("[1, 2,]").startswith("Invalid JSON"))

    def test_surrounding_whitespace_is_fine(self):
        self.assertEqual(json_check('  {"a": 1}\n'), "Valid JSON: object with keys: a")


if __name__ == "__main__":
    unittest.main()
