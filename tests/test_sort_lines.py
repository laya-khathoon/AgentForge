"""Basic results of the sort_lines tool."""
import unittest

from app.tools.sort_lines import sort_lines


class SortLinesTests(unittest.TestCase):
    def test_lines_come_back_in_order_ignoring_case(self):
        self.assertEqual(sort_lines("banana\nApple\ncherry"),
                         "Read 3 lines, kept 3.\nApple\nbanana\ncherry")

    def test_duplicates_and_blank_lines_are_dropped(self):
        self.assertEqual(sort_lines("b\na\nb\n\n"),
                         "Read 4 lines, kept 2, dropped 1 duplicate, dropped 1 blank line.\na\nb")

    def test_singular_counts_read_naturally(self):
        self.assertIn("dropped 1 duplicate", sort_lines("a\na\nb"))
        self.assertIn("dropped 2 duplicates", sort_lines("a\na\na"))

    def test_spaces_around_a_line_are_trimmed(self):
        self.assertEqual(sort_lines("  b  \n a "), "Read 2 lines, kept 2.\na\nb")

    def test_same_word_in_two_cases_is_kept_twice(self):
        self.assertEqual(sort_lines("Apple\napple"),
                         "Read 2 lines, kept 2.\nApple\napple")


if __name__ == "__main__":
    unittest.main()
