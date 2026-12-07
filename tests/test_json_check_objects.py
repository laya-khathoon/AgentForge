"""json_check detail for objects."""
import unittest

from app.tools.json_check import json_check


class JsonCheckObjectTests(unittest.TestCase):
    def test_keys_are_listed_in_order(self):
        self.assertEqual(json_check('{"b": 1, "a": 2}'),
                         "Valid JSON: object with keys: b, a")

    def test_empty_object(self):
        self.assertEqual(json_check("{}"), "Valid JSON: object with no keys")

    def test_only_top_level_keys_are_listed(self):
        self.assertEqual(json_check('{"a": {"inner": 1}}'),
                         "Valid JSON: object with keys: a")


if __name__ == "__main__":
    unittest.main()
