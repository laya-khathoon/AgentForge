"""json_check detail for arrays."""
import unittest

from app.tools.json_check import json_check


class JsonCheckArrayTests(unittest.TestCase):
    def test_empty_array(self):
        self.assertEqual(json_check("[]"), "Valid JSON: array of 0 items")

    def test_one_item_uses_the_singular(self):
        self.assertEqual(json_check("[7]"), "Valid JSON: array of 1 item")

    def test_nested_arrays_count_only_the_top_level(self):
        self.assertEqual(json_check("[[1, 2], [3]]"), "Valid JSON: array of 2 items")


if __name__ == "__main__":
    unittest.main()
