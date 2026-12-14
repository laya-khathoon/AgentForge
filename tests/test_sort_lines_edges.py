"""Edges of the sort_lines tool: nothing to sort, and very long input."""
import unittest

from app.tools.sort_lines import sort_lines


class SortLinesEdgeTests(unittest.TestCase):
    def test_empty_input_asks_for_lines(self):
        self.assertIn("No text given", sort_lines(""))
        self.assertIn("No text given", sort_lines("   \n  \n"))

    def test_blank_lines_only_says_nothing_to_sort(self):
        self.assertIn("No text given", sort_lines("\n \n\t\n"))

    def test_non_string_argument_is_refused(self):
        self.assertIn("Cannot sort", sort_lines(["a", "b"]))

    def test_too_much_text_is_refused(self):
        self.assertIn("Input too long", sort_lines("x\n" * 4000))

    def test_long_lists_are_capped_at_forty_lines(self):
        text = "\n".join(f"item{n:02d}" for n in range(45))
        result = sort_lines(text)
        self.assertIn("kept 45", result)
        self.assertIn("... and 5 more", result)


if __name__ == "__main__":
    unittest.main()
