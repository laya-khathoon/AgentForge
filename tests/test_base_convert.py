"""Results of the base_convert tool."""
import unittest

from app.tools.base_convert import base_convert


class BaseConvertTests(unittest.TestCase):
    def test_decimal_to_hex(self):
        self.assertEqual(base_convert("255 to hex"), "255 is 0xff in base 16")

    def test_hex_prefix_to_decimal(self):
        self.assertEqual(base_convert("0xff to decimal"), "0xff is 255 in base 10")

    def test_binary_prefix_to_decimal(self):
        self.assertEqual(base_convert("0b1010 to dec"), "0b1010 is 10 in base 10")

    def test_octal(self):
        self.assertEqual(base_convert("8 to octal"), "8 is 0o10 in base 8")

    def test_negative_number(self):
        self.assertEqual(base_convert("-8 to binary"), "-8 is -0b1000 in base 2")

    def test_zero(self):
        self.assertEqual(base_convert("0 to bin"), "0 is 0b0 in base 2")

    def test_capital_letters_are_fine(self):
        self.assertEqual(base_convert("0XFF TO DECIMAL"), "0xff is 255 in base 10"
                         .replace("0xff", "0XFF"))


if __name__ == "__main__":
    unittest.main()
