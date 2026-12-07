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

    def test_long_key_lists_are_shortened(self):
        text = "{" + ", ".join(f'"k{i}": {i}' for i in range(12)) + "}"
        result = json_check(text)
        self.assertIn("k9", result)
        self.assertNotIn("k10", result)
        self.assertTrue(result.endswith("and 2 more"))


if __name__ == "__main__":
    unittest.main()
