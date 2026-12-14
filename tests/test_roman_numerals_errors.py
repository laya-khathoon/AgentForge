"""Refusals and edges of the roman_numerals tool."""
import unittest

from app.tools.roman_numerals import roman_numerals


class RomanNumeralsErrorTests(unittest.TestCase):
    def test_empty_input_asks_for_something(self):
        self.assertIn("No input given", roman_numerals(""))
        self.assertIn("No input given", roman_numerals("   "))

    def test_zero_and_numbers_above_3999_are_out_of_range(self):
        self.assertEqual(roman_numerals("0"), "Number out of range (1 to 3999)")
        self.assertEqual(roman_numerals("4000"), "Number out of range (1 to 3999)")

    def test_non_string_argument_is_refused(self):
        self.assertIn("Cannot convert", roman_numerals(12))

    def test_words_are_refused(self):
        self.assertIn("Not a number or a Roman numeral", roman_numerals("hello"))
        self.assertIn("Not a number or a Roman numeral", roman_numerals("!!!"))

    def test_four_repeated_letters_are_refused(self):
        self.assertIn("Not a well-formed Roman numeral", roman_numerals("IIII"))
        self.assertIn("Not a well-formed Roman numeral", roman_numerals("MMMM"))

    def test_subtracting_the_wrong_way_is_refused(self):
        self.assertIn("Not a well-formed Roman numeral", roman_numerals("VX"))
        self.assertIn("Not a well-formed Roman numeral", roman_numerals("IC"))


if __name__ == "__main__":
    unittest.main()
