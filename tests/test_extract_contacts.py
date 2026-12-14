"""Basic results of the extract_contacts tool."""
import unittest

from app.tools.extract_contacts import extract_contacts


class ExtractContactsTests(unittest.TestCase):
    def test_finds_emails_and_links(self):
        text = "Mail a@b.com or c@d.org. See https://example.com/page"
        self.assertEqual(
            extract_contacts(text),
            "Emails (2): a@b.com, c@d.org\nLinks (1): https://example.com/page",
        )

    def test_each_address_is_listed_once(self):
        text = "a@b.com wrote, then a@b.com wrote again"
        self.assertEqual(extract_contacts(text), "Emails (1): a@b.com")

    def test_punctuation_after_a_link_is_dropped(self):
        text = "(see https://example.com/x). And https://example.com/y,"
        self.assertEqual(
            extract_contacts(text),
            "Links (2): https://example.com/x, https://example.com/y",
        )

    def test_emails_keep_the_order_they_appeared_in(self):
        self.assertEqual(extract_contacts("z@a.com then a@b.com"),
                         "Emails (2): z@a.com, a@b.com")

    def test_long_lists_are_capped(self):
        text = " ".join(f"user{n}@example.com" for n in range(12))
        result = extract_contacts(text)
        self.assertIn("Emails (12):", result)
        self.assertIn("... and 2 more", result)

    def test_text_without_contacts_says_so(self):
        self.assertEqual(extract_contacts("just a plain sentence"),
                         "No email addresses or links found.")


if __name__ == "__main__":
    unittest.main()
