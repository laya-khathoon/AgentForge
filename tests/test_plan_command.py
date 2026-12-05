"""Offline tests for the /plan command in the terminal chat."""
import unittest
from unittest.mock import Mock

from app.main import run_chat


class PlanCommandTests(unittest.TestCase):
    def session(self, entries, responder):
        output = []
        run_chat("m", input_fn=Mock(side_effect=entries),
                 output_fn=output.append, chat_fn=responder)
        return output

    def test_plan_shows_steps_and_final_answer(self):
        responder = Mock(side_effect=[
            "1. First\n2. Second",  # the plan
            "Step one done.",  # step 1 answer
            "Step two done.",  # step 2 answer
            "Everything finished.",  # combined final answer
        ])
        output = self.session(["/plan do two things", "/exit"], responder)
        self.assertIn("Plan:", output)
        self.assertIn("  1. First", output)
        self.assertIn("  2. Second", output)
        self.assertIn("AgentForge: Everything finished.", output)

    def test_bare_plan_shows_usage_without_calling_the_model(self):
        responder = Mock()
        output = self.session(["/plan", "/exit"], responder)
        self.assertTrue(any(line.startswith("Usage: /plan") for line in output))
        responder.assert_not_called()

    def test_plan_answer_is_kept_in_history(self):
        responder = Mock(side_effect=[
            "I cannot plan that.", "Fallback answer.",  # /plan turn
            "Later reply.",  # normal turn
        ])
        self.session(["/plan something", "next question", "/exit"], responder)
        last = responder.call_args_list[-1].args[0]
        contents = [m["content"] for m in last]
        self.assertIn("/plan something", contents)
        self.assertIn("Fallback answer.", contents)
        self.assertEqual(contents[-1], "next question")


if __name__ == "__main__":
    unittest.main()
