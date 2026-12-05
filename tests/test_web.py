"""Offline tests for the web UI, using a fake model through TestClient."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from app.tools import note_writer
from app.web import create_app


def make_client(responder):
    app = create_app(chat_fn=responder, model="m")
    return TestClient(app)


class WebChatTests(unittest.TestCase):
    def test_page_loads(self):
        client = make_client(Mock())
        response = client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("AgentForge", response.text)

    def test_plain_message_returns_reply_and_keeps_history(self):
        responder = Mock(side_effect=["First reply", "Second reply"])
        client = make_client(responder)
        first = client.post("/api/chat", json={"message": "Hi"})
        self.assertEqual(first.json()["reply"], "First reply")
        self.assertFalse(first.json()["pending_approval"])
        second = client.post("/api/chat", json={"message": "Again"})
        self.assertEqual(second.json()["reply"], "Second reply")
        messages = responder.call_args_list[-1].args[0]
        self.assertEqual([m["role"] for m in messages],
                         ["system", "user", "assistant", "user"])

    def test_tools_and_reset_commands(self):
        responder = Mock(return_value="OK")
        client = make_client(responder)
        tools = client.post("/api/chat", json={"message": "/tools"})
        self.assertIn("calculate", tools.json()["reply"])
        client.post("/api/chat", json={"message": "Hi"})
        cleared = client.post("/api/chat", json={"message": "/reset"})
        self.assertIn("cleared", cleared.json()["reply"])
        client.post("/api/chat", json={"message": "fresh"})
        messages = responder.call_args_list[-1].args[0]
        self.assertEqual([m["role"] for m in messages], ["system", "user"])

    def test_empty_and_overlong_messages_rejected(self):
        client = make_client(Mock())
        self.assertEqual(client.post("/api/chat", json={"message": ""}).status_code, 422)
        self.assertEqual(
            client.post("/api/chat", json={"message": "x" * 4001}).status_code, 422)

    def test_plan_command_falls_back_and_answers(self):
        responder = Mock(side_effect=["I cannot plan that.", "Plain answer."])
        client = make_client(responder)
        response = client.post("/api/chat", json={"message": "/plan hello"})
        self.assertEqual(response.json()["reply"], "Plain answer.")

    def test_bare_plan_shows_usage(self):
        client = make_client(Mock())
        response = client.post("/api/chat", json={"message": "/plan"})
        self.assertTrue(response.json()["reply"].startswith("Usage: /plan"))


class WebApprovalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.notes = Path(self.tmp.name) / "notes"
        patcher = patch.object(note_writer, "NOTES_DIR", self.notes)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_write_asks_then_yes_saves(self):
        responder = Mock(side_effect=["TOOL: save_note web.md: hello", "Saved it."])
        client = make_client(responder)
        asked = client.post("/api/chat", json={"message": "save a note"})
        body = asked.json()
        self.assertTrue(body["pending_approval"])
        self.assertIn("wants to run 'save_note'", body["reply"])
        self.assertFalse(self.notes.exists())
        done = client.post("/api/chat", json={"message": "yes"})
        self.assertEqual(done.json()["reply"], "Saved it.")
        self.assertFalse(done.json()["pending_approval"])
        self.assertEqual((self.notes / "web.md").read_text(), "hello\n")

    def test_anything_else_cancels(self):
        responder = Mock(return_value="TOOL: save_note web.md: hello")
        client = make_client(responder)
        client.post("/api/chat", json={"message": "save a note"})
        canceled = client.post("/api/chat", json={"message": "no"})
        self.assertIn("Canceled", canceled.json()["reply"])
        self.assertFalse(self.notes.exists())
        self.assertEqual(responder.call_count, 1)

    def test_declined_state_does_not_leak_into_next_turn(self):
        responder = Mock(side_effect=["TOOL: save_note web.md: hello", "Normal reply."])
        client = make_client(responder)
        client.post("/api/chat", json={"message": "save a note"})
        client.post("/api/chat", json={"message": "no"})
        reply = client.post("/api/chat", json={"message": "how are you"})
        self.assertEqual(reply.json()["reply"], "Normal reply.")


if __name__ == "__main__":
    unittest.main()
