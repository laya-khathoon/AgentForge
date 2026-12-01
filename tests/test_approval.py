"""Offline tests for the approval prompt."""
import unittest
from unittest.mock import Mock

from app.agent.approval import ask_approval


class ApprovalTests(unittest.TestCase):
    def ask(self, answer, argument="a.md: hi"):
        output = []
        allowed = ask_approval("save_note", argument,
                               input_fn=Mock(return_value=answer), output_fn=output.append)
        return allowed, output

    def test_yes_allows_in_any_case_with_spaces(self):
        for answer in ("yes", "YES", "  Yes  "):
            with self.subTest(answer=answer):
                self.assertTrue(self.ask(answer)[0])

    def test_anything_else_cancels(self):
        for answer in ("", "y", "no", "yeah", "yes please", "ok"):
            with self.subTest(answer=answer):
                self.assertFalse(self.ask(answer)[0])

    def test_shows_tool_and_argument(self):
        _, output = self.ask("no")
        self.assertIn("save_note", output[0])
        self.assertIn("a.md: hi", output[0])

    def test_long_argument_is_shortened(self):
        _, output = self.ask("no", argument="x" * 500)
        self.assertLess(len(output[0]), 300)
        self.assertTrue(output[0].endswith("..."))

    def test_end_of_input_cancels(self):
        allowed = ask_approval("t", "a", input_fn=Mock(side_effect=EOFError),
                               output_fn=lambda _: None)
        self.assertFalse(allowed)


if __name__ == "__main__":
    unittest.main()
