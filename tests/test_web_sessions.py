"""Each visitor gets their own conversation, approval and cookie."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from app.tools import note_writer
from app.web import SESSION_COOKIE, create_app


def make_app(responder):
    return create_app(chat_fn=responder, model="m")


def last_messages(responder):
    """The conversation the model was asked, as one searchable string."""
    sent = responder.call_args_list[-1].args[0]
    return " ".join(str(message.get("content", "")) for message in sent)


class VisitorIsolationTests(unittest.TestCase):
    def test_two_visitors_do_not_share_history(self):
        responder = Mock(side_effect=["First visitor reply", "Second visitor reply"])
        app = make_app(responder)
        first = TestClient(app)
        second = TestClient(app)
        first.post("/api/chat", json={"message": "MY-PRIVATE-QUESTION"})
        second.post("/api/chat", json={"message": "someone else here"})
        text = last_messages(responder)
        self.assertIn("someone else here", text)
        self.assertNotIn("MY-PRIVATE-QUESTION", text)

    def test_first_reply_sets_a_private_session_cookie(self):
        client = TestClient(make_app(Mock(return_value="ok")))
        response = client.post("/api/chat", json={"message": "hi"})
        self.assertTrue(response.cookies.get(SESSION_COOKIE))
        self.assertIn("httponly", response.headers.get("set-cookie", "").lower())

    def test_the_cookie_keeps_the_conversation(self):
        responder = Mock(side_effect=["one", "two"])
        client = TestClient(make_app(responder))
        client.post("/api/chat", json={"message": "EARLIER-MESSAGE"})
        client.post("/api/chat", json={"message": "second"})
        self.assertIn("EARLIER-MESSAGE", last_messages(responder))

    def test_unknown_cookie_starts_a_fresh_conversation(self):
        responder = Mock(side_effect=["one", "two"])
        client = TestClient(make_app(responder))
        client.post("/api/chat", json={"message": "EARLIER-MESSAGE"})
        client.cookies.clear()
        client.cookies.set(SESSION_COOKIE, "not-a-real-token")
        response = client.post("/api/chat", json={"message": "second"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("EARLIER-MESSAGE", last_messages(responder))
        self.assertNotEqual(response.cookies.get(SESSION_COOKIE), "not-a-real-token")

    def test_oldest_visitor_is_dropped_when_the_store_is_full(self):
        responder = Mock(return_value="ok")
        app = make_app(responder)
        with patch("app.web.MAX_SESSIONS", 2):
            first, second, third = TestClient(app), TestClient(app), TestClient(app)
            first.post("/api/chat", json={"message": "VISITOR-A-QUESTION"})
            second.post("/api/chat", json={"message": "b first"})
            third.post("/api/chat", json={"message": "c first"})
            first.post("/api/chat", json={"message": "a again"})
        self.assertNotIn("VISITOR-A-QUESTION", last_messages(responder))


class VisitorApprovalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.notes = Path(self.tmp.name) / "notes"
        patcher = patch.object(note_writer, "NOTES_DIR", self.notes)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_one_visitor_cannot_approve_another_visitors_write(self):
        responder = Mock(side_effect=[
            "TOOL: save_note web.md: hello",   # the first visitor asks for a write
            "Nothing pending here.",            # the second visitor's plain reply
            "Saved it.",                        # the first visitor's approval
        ])
        app = make_app(responder)
        first = TestClient(app)
        second = TestClient(app)

        asked = first.post("/api/chat", json={"message": "save a note"})
        self.assertTrue(asked.json()["pending_approval"])

        other = second.post("/api/chat", json={"message": "yes"})
        self.assertEqual(other.json()["reply"], "Nothing pending here.")
        self.assertFalse(other.json()["pending_approval"])
        self.assertFalse(self.notes.exists())

        done = first.post("/api/chat", json={"message": "yes"})
        self.assertEqual(done.json()["reply"], "Saved it.")
        self.assertEqual((self.notes / "web.md").read_text(), "hello\n")


if __name__ == "__main__":
    unittest.main()
