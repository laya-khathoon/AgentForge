"""Accented letters in slugify."""
import unittest

from app.tools.slugify import slugify


class SlugifyAccentTests(unittest.TestCase):
    def test_common_accents_are_folded(self):
        self.assertEqual(slugify("Crème Brûlée"), "Slug: creme-brulee")

    def test_spanish_and_german_letters(self):
        self.assertEqual(slugify("Año Nuevo über alles"), "Slug: ano-nuevo-uber-alles")

    def test_letters_without_a_plain_form_are_dropped(self):
        self.assertEqual(slugify("日本 Tokyo"), "Slug: tokyo")


if __name__ == "__main__":
    unittest.main()
