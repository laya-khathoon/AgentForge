"""Offline tests: write tools run only after approval, using a fake model."""
import unittest
from unittest.mock import Mock, patch

from app.agent.tool_chat import answer_with_tools

WRITE = frozenset({"get_current_time"})  # stand-in write tool for the gate


class WriteApprovalTests(unittest.TestCase):
    def ask(self, approve):
        fake = Mock(side_effect=["TOOL: get_current_time", "Done."])
        with patch("app.agent.tool_chat.WRITE_TOOLS", WRITE), \
                patch("app.agent.tool_chat.run_tool", return_value="RAN") as run:
            answer = answer_with_tools(fake, [{"role": "user", "content": "go"}], "m",
                                       approve=approve)
        return answer, run, fake

    def test_approved_write_runs(self):
        approve = Mock(return_value=True)
        answer, run, fake = self.ask(approve)
        self.assertEqual(answer, "Done.")
        run.assert_called_once()
        approve.assert_called_once_with("get_current_time", None)
        self.assertIn("RAN", fake.call_args_list[1].args[0][-1]["content"])

    def test_declined_write_does_not_run(self):
        answer, run, fake = self.ask(Mock(return_value=False))
        run.assert_not_called()
        self.assertIn("declined", fake.call_args_list[1].args[0][-1]["content"])

    def test_no_approve_function_means_decline(self):
        _, run, _ = self.ask(None)
        run.assert_not_called()

    def test_read_only_tools_never_ask(self):
        approve = Mock(return_value=False)
        fake = Mock(side_effect=["TOOL: calculate 1 + 1", "2"])
        with patch("app.agent.tool_chat.WRITE_TOOLS", frozenset()):
            answer_with_tools(fake, [{"role": "user", "content": "x"}], "m", approve=approve)
        approve.assert_not_called()


if __name__ == "__main__":
    unittest.main()
