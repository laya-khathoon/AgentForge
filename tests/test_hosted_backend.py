"""Offline tests for the hosted (OpenAI-compatible) backend and web guards."""
import io
import json
import os
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from fastapi.testclient import TestClient

from app.main import ChatError, chat, default_model, system_message
from app.web import create_app

OPENAI_ENV = {"AGENTFORGE_BACKEND": "openai", "OPENAI_API_KEY": "test-key"}


class HostedBackendTests(unittest.TestCase):
    def test_missing_key_is_a_friendly_error(self):
        with patch.dict(os.environ, {"AGENTFORGE_BACKEND": "openai"}, clear=False):
            os.environ.pop("OPENAI_API_KEY", None)
            with self.assertRaisesRegex(ChatError, "OPENAI_API_KEY"):
                chat([{"role": "user", "content": "hi"}])

    def test_openai_request_shape_and_reply(self):
        with patch.dict(os.environ, OPENAI_ENV, clear=False):
            with patch("app.main.urlopen") as open_url:
                open_url.return_value.__enter__.return_value = io.BytesIO(
                    b'{"choices": [{"message": {"role": "assistant",'
                    b' "content": " Hi there "}}]}')
                reply = chat([{"role": "user", "content": "hi"}], model="m1")
        self.assertEqual(reply, "Hi there")
        request = open_url.call_args.args[0]
        self.assertTrue(request.full_url.endswith("/chat/completions"))
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        self.assertEqual(json.loads(request.data)["model"], "m1")

    def test_hosted_http_errors_are_friendly(self):
        cases = {401: "API key", 429: "rate limited", 500: "HTTP 500"}
        for status, expected in cases.items():
            with self.subTest(status=status):
                error = HTTPError("u", status, "failed", None, None)
                with patch.dict(os.environ, OPENAI_ENV, clear=False):
                    with patch("app.main.urlopen", side_effect=error):
                        with self.assertRaisesRegex(ChatError, expected):
                            chat([])

    def test_default_model_and_system_message_follow_backend(self):
        with patch.dict(os.environ, {"AGENTFORGE_BACKEND": "openai"}, clear=False):
            self.assertIn("gemini", default_model())
            self.assertIn("public demo", system_message()["content"])
        with patch.dict(os.environ, {"AGENTFORGE_BACKEND": "ollama"}, clear=False):
            self.assertEqual(default_model(), "llama3.2:3b")
            self.assertIn("local chat assistant", system_message()["content"])


class PublicWebGuardTests(unittest.TestCase):
    def test_hosted_page_is_honest_about_where_messages_go(self):
        with patch.dict(os.environ, {"AGENTFORGE_BACKEND": "openai"}, clear=False):
            client = TestClient(create_app(chat_fn=Mock(return_value="x")))
            page = client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("model API", page.text)
        self.assertNotIn("nothing leaves this machine", page.text)

    def test_local_page_keeps_the_local_subtitle(self):
        with patch.dict(os.environ, {"AGENTFORGE_BACKEND": "ollama"}, clear=False):
            client = TestClient(create_app(chat_fn=Mock(return_value="x")))
            page = client.get("/")
        self.assertIn("nothing leaves this machine", page.text)

    def test_rate_limit_only_when_public(self):
        responder = Mock(return_value="ok")
        env = {"AGENTFORGE_PUBLIC": "1", "AGENTFORGE_BACKEND": "openai"}
        with patch.dict(os.environ, env, clear=False):
            client = TestClient(create_app(chat_fn=responder))
            last = None
            for _ in range(20):
                last = client.post("/api/chat", json={"message": "hi"})
                self.assertEqual(last.status_code, 200)
            blocked = client.post("/api/chat", json={"message": "hi"})
        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(responder.call_count, 20)

    def test_no_rate_limit_when_not_public(self):
        responder = Mock(return_value="ok")
        with patch.dict(os.environ, {"AGENTFORGE_BACKEND": "openai"}, clear=False):
            os.environ.pop("AGENTFORGE_PUBLIC", None)
            client = TestClient(create_app(chat_fn=responder))
            for _ in range(25):
                response = client.post("/api/chat", json={"message": "hi"})
                self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
