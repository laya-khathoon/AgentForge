"""Offline tests for the word_frequency tool."""
import unittest

from app.tools.word_frequency import word_frequency


class WordFrequencyTests(unittest.TestCase):
    def test_repeated_words_come_first(self):
        result = word_frequency("the cat and the dog and the bird")
        self.assertEqual(
            result,
            "Most repeated words (5 different): the 3, and 2, cat 1, dog 1, bird 1",
        )

    def test_case_is_ignored(self):
        self.assertIn("laya 2", word_frequency("Laya and LAYA"))

    def test_punctuation_does_not_split_a_word(self):
        self.assertIn("world 2", word_frequency("Hello, world! World."))

    def test_short_words_are_skipped(self):
        self.assertNotIn(" a ", " " + word_frequency("a a a an an of of") + " ")

    def test_only_short_words_is_explained(self):
        self.assertEqual(word_frequency("a b c"), "No words of 3 letters or more to count")

    def test_empty_input_is_explained(self):
        self.assertIn("Nothing to count", word_frequency(""))
        self.assertIn("Nothing to count", word_frequency(None))
        self.assertIn("Nothing to count", word_frequency("   "))

    def test_non_text_is_refused(self):
        self.assertIn("give some text", word_frequency(42))

    def test_huge_text_is_refused(self):
        self.assertIn("too long", word_frequency("a " * 20000))

    def test_at_most_five_words_are_listed(self):
        text = " ".join(["alpha", "bravo", "charlie", "delta", "echo", "foxtrot"])
        self.assertEqual(word_frequency(text).count(","), 4)


if __name__ == "__main__":
    unittest.main()
