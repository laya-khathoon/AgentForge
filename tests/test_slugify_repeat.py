"""A slug fed back in should come out the same."""
import unittest

from app.tools.slugify import slugify


class SlugifyRepeatTests(unittest.TestCase):
    def test_slug_of_a_slug_is_unchanged(self):
        first = slugify("Café Menu: Winter 2026!").removeprefix("Slug: ")
        self.assertEqual(slugify(first).removeprefix("Slug: "), first)

    def test_case_does_not_change_the_slug(self):
        self.assertEqual(slugify("MiXeD Case"), slugify("mixed case"))


if __name__ == "__main__":
    unittest.main()
