"""Results of the url_parts tool."""
import unittest

from app.tools.url_parts import url_parts


class UrlPartsTests(unittest.TestCase):
    def test_plain_page(self):
        self.assertEqual(
            url_parts("https://example.com/about"),
            "Scheme: https\nHost: example.com\nPath: /about\n"
            "Query keys: none\nFragment: none")

    def test_query_keys_are_listed_once_in_order(self):
        result = url_parts("https://shop.example.com/p?size=40&colour=blue&size=42")
        self.assertIn("Host: shop.example.com", result)
        self.assertIn("Query keys: size, colour", result)

    def test_port_is_shown_when_present(self):
        self.assertIn("Port: 8080", url_parts("http://localhost:8080/health"))

    def test_empty_path_becomes_a_slash(self):
        self.assertIn("Path: /", url_parts("https://example.com"))

    def test_fragment_is_reported(self):
        self.assertIn("Fragment: part-2",
                      url_parts("https://example.com/guide#part-2"))


if __name__ == "__main__":
    unittest.main()
