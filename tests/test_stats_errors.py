"""Refusals of the stats tool."""
import unittest

from app.tools.stats import stats


class StatsErrorTests(unittest.TestCase):
    def test_empty_input(self):
        self.assertIn("No numbers", stats(""))
        self.assertIn("No numbers", stats("   "))
        self.assertIn("No numbers", stats(None))

    def test_non_text_input(self):
        self.assertIn("give text", stats(42))

    def test_words_are_refused(self):
        self.assertIn("ordinary numbers", stats("1, two, 3"))

    def test_infinity_and_nan_are_refused(self):
        self.assertIn("ordinary numbers", stats("1 inf"))
        self.assertIn("ordinary numbers", stats("nan 2"))

    def test_too_long_input(self):
        self.assertIn("too long", stats("1 " * 300))

    def test_too_many_numbers(self):
        self.assertIn("Too many numbers", stats(" ".join(["1"] * 101)))

    def test_exactly_the_number_limit_is_allowed(self):
        self.assertIn("count 100", stats(" ".join(["1"] * 100)))


if __name__ == "__main__":
    unittest.main()
