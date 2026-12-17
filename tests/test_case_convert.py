"""Basic results of the case_convert tool."""
import unittest

from app.tools.case_convert import case_convert


class CaseConvertTests(unittest.TestCase):
    def test_snake_case(self):
        self.assertEqual(case_convert("snake: Hello World"),
                         "snake: hello_world")

    def test_kebab_case(self):
        self.assertEqual(case_convert("kebab: Hello World"),
                         "kebab: hello-world")

    def test_camel_case(self):
        self.assertEqual(case_convert("camel: Hello World"),
                         "camel: helloWorld")

    def test_title_case(self):
        self.assertEqual(case_convert("title: hello world"),
                         "title: Hello World")

    def test_the_style_may_be_written_in_any_case(self):
        self.assertEqual(case_convert("SNAKE: Hello World"),
                         "snake: hello_world")


if __name__ == "__main__":
    unittest.main()
