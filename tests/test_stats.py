"""Results of the stats tool."""
import unittest

from app.tools.stats import stats


class StatsTests(unittest.TestCase):
    def test_commas(self):
        self.assertEqual(
            stats("4, 8, 15, 16"),
            "count 4, sum 43, mean 10.75, median 11.5, min 4, max 16")

    def test_spaces(self):
        self.assertEqual(
            stats("1 2 3"),
            "count 3, sum 6, mean 2, median 2, min 1, max 3")

    def test_single_number(self):
        self.assertEqual(
            stats("7"), "count 1, sum 7, mean 7, median 7, min 7, max 7")

    def test_unsorted_input_gives_the_right_median(self):
        self.assertIn("median 5", stats("9 1 5"))

    def test_negative_and_decimal_numbers(self):
        self.assertIn("min -2.5", stats("-2.5, 0, 2.5"))
        self.assertIn("mean 0", stats("-2.5, 0, 2.5"))

    def test_mean_is_rounded_to_four_places(self):
        self.assertIn("mean 3.3333", stats("1 2 10"))


if __name__ == "__main__":
    unittest.main()
