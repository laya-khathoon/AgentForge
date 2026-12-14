"""Basic results of the roman_numerals tool."""
import unittest

from app.tools.roman_numerals import roman_numerals


class RomanNumeralsTests(unittest.TestCase):
    def test_year_1987(self):
        self.assertEqual(roman_numerals("1987"), "Roman: MCMLXXXVII")

    def test_four_uses_subtraction(self):
        self.assertEqual(roman_numerals("4"), "Roman: IV")
        self.assertEqual(roman_numerals("9"), "Roman: IX")
        self.assertEqual(roman_numerals("40"), "Roman: XL")

    def test_largest_number_is_all_ms(self):
        self.assertEqual(roman_numerals("3999"), "Roman: MMMCMXCIX")

    def test_numeral_goes_back_to_a_number(self):
        self.assertEqual(roman_numerals("MCMLXXXVII"), "Number: 1987")

    def test_lowercase_numeral_is_accepted(self):
        self.assertEqual(roman_numerals("xiv"), "Number: 14")

    def test_every_number_round_trips(self):
        for value in range(1, 101):
            with self.subTest(value=value):
                roman = roman_numerals(str(value)).split(": ")[1]
                self.assertEqual(roman_numerals(roman), f"Number: {value}")


if __name__ == "__main__":
    unittest.main()
