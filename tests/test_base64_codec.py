"""Results of the base64_codec tool."""
import unittest

from app.tools.base64_codec import base64_codec


class Base64CodecTests(unittest.TestCase):
    def test_encode_hello(self):
        self.assertEqual(base64_codec("encode hello"), "Base64: aGVsbG8=")

    def test_decode_hello(self):
        self.assertEqual(base64_codec("decode aGVsbG8="), "Text: hello")

    def test_round_trip_of_a_sentence(self):
        text = "the quick brown fox, 42 times"
        encoded = base64_codec("encode " + text).removeprefix("Base64: ")
        self.assertEqual(base64_codec("decode " + encoded), "Text: " + text)

    def test_padding_is_required(self):
        self.assertEqual(base64_codec("decode aGVsbG8"), "That is not valid base64.")

    def test_a_non_base64_character_is_refused(self):
        self.assertEqual(base64_codec("decode aGVsbG8*"), "That is not valid base64.")

    def test_bytes_that_are_not_text_are_shown_as_hex(self):
        self.assertEqual(base64_codec("decode //79"), "Decoded 3 bytes, which are not text: fffefd")

    def test_the_direction_must_come_first(self):
        self.assertTrue(base64_codec("hello").startswith("Start with 'encode' or 'decode'"))

    def test_empty_input_is_refused(self):
        self.assertIn("No text given", base64_codec("   "))
        self.assertIn("No text given", base64_codec(None))

    def test_a_non_string_argument_is_refused(self):
        self.assertIn("Cannot convert", base64_codec(42))

    def test_a_missing_text_is_refused(self):
        self.assertIn("Give the text", base64_codec("encode"))

    def test_long_input_is_refused(self):
        self.assertIn("Input too long", base64_codec("encode " + "a" * 20001))


if __name__ == "__main__":
    unittest.main()
