"""The 60 character cap on a slug."""
import unittest

from app.tools.slugify import slugify


class SlugifyLengthTests(unittest.TestCase):
    def test_short_slug_is_untouched(self):
        self.assertEqual(slugify("one two"), "Slug: one-two")

    def test_long_slug_is_cut_at_a_hyphen(self):
        reply = slugify("word " * 30)
        slug = reply.removeprefix("Slug: ")
        self.assertLessEqual(len(slug), 60)
        self.assertFalse(slug.endswith("-"))
        self.assertTrue(all(part == "word" for part in slug.split("-")))

    def test_one_very_long_word_is_cut_hard(self):
        slug = slugify("x" * 150).removeprefix("Slug: ")
        self.assertEqual(slug, "x" * 60)

    def test_exactly_sixty_characters_is_kept(self):
        self.assertEqual(slugify("y" * 60), "Slug: " + "y" * 60)


if __name__ == "__main__":
    unittest.main()
