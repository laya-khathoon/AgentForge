"""Results of the hash_text tool."""
import hashlib
import unittest

from app.tools.hash_text import hash_text


class HashTextTests(unittest.TestCase):
    def test_known_vector(self):
        expected = hashlib.sha256(b"hello world").hexdigest()
        self.assertEqual(
            hash_text("hello world"),
            f"SHA-256: {expected}\nLength: 11 characters")

    def test_same_text_gives_same_hash(self):
        self.assertEqual(hash_text("Laya"), hash_text("Laya"))

    def test_one_letter_change_changes_the_hash(self):
        self.assertNotEqual(hash_text("note"), hash_text("notes"))

    def test_reports_the_length_in_characters(self):
        self.assertIn("Length: 4 characters", hash_text("abcd"))

    def test_accents_and_emoji_are_hashed_as_utf8(self):
        expected = hashlib.sha256("café ☕".encode("utf-8")).hexdigest()
        self.assertIn(expected, hash_text("café ☕"))


if __name__ == "__main__":
    unittest.main()
