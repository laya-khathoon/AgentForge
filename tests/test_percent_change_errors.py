"""Refusals of the percent_change tool."""
import unittest

from app.tools.percent_change import percent_change


class PercentChangeErrorTests(unittest.TestCase):
    def test_empty_input_is_explained(self):
        self.assertIn("Nothing to compare", percent_change(""))
        self.assertIn("Nothing to compare", percent_change(None))

    def test_zero_start_is_refused(self):
        self.assertIn("from zero", percent_change("0 to 3"))

    def test_words_are_refused(self):
        self.assertIn("ordinary numbers", percent_change("ten to twenty"))

    def test_infinity_and_nan_are_refused(self):
        self.assertIn("ordinary numbers", percent_change("inf to 3"))
        self.assertIn("ordinary numbers", percent_change("nan to 3"))

    def test_wrong_shape_is_explained(self):
        self.assertIn("Please use the form", percent_change("1 to 2 to 3"))
        self.assertIn("Please use the form", percent_change("80"))

    def test_oversized_input_is_refused(self):
        self.assertIn("too long", percent_change("1" * 200 + " to 2"))

    def test_non_text_is_refused(self):
        self.assertIn("Cannot compare", percent_change(42))


if __name__ == "__main__":
    unittest.main()
