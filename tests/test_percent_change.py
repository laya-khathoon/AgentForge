"""Results of the percent_change tool."""
import unittest

from app.tools.percent_change import percent_change


class PercentChangeTests(unittest.TestCase):
    def test_increase(self):
        self.assertEqual(percent_change("80 to 100"), "25% increase (from 80 to 100)")

    def test_decrease(self):
        self.assertEqual(percent_change("100 to 80"), "20% decrease (from 100 to 80)")

    def test_no_change(self):
        self.assertEqual(percent_change("5 to 5"), "No change (5 to 5)")

    def test_decimals_are_rounded_to_two_places(self):
        self.assertEqual(percent_change("3 to 4"), "33.33% increase (from 3 to 4)")

    def test_negative_old_value_uses_its_size(self):
        self.assertIn("increase", percent_change("-10 to 5"))


if __name__ == "__main__":
    unittest.main()
