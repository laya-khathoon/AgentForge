"""Offline tests for the configurable Ollama URL (used by the Docker image)."""
import io
import os
import unittest
from unittest.mock import patch

from app.main import DEFAULT_CHAT_URL, chat, chat_url


class ChatUrlTests(unittest.TestCase):
    def test_default_is_localhost(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("OLLAMA_BASE_URL", None)
            self.assertEqual(chat_url(), DEFAULT_CHAT_URL)

    def test_env_override_and_trailing_slash(self):
        with patch.dict(os.environ,
                        {"OLLAMA_BASE_URL": "http://host.docker.internal:11434/"}):
            self.assertEqual(chat_url(), "http://host.docker.internal:11434/api/chat")

    @patch("app.main.urlopen")
    def test_chat_uses_the_override(self, open_url):
        open_url.return_value.__enter__.return_value = io.BytesIO(
            b'{"message": {"role": "assistant", "content": "Hi"}}')
        with patch.dict(os.environ, {"OLLAMA_BASE_URL": "http://ollama:11434"}):
            chat([{"role": "user", "content": "Hi"}], model="m")
        self.assertEqual(open_url.call_args.args[0].full_url,
                         "http://ollama:11434/api/chat")


if __name__ == "__main__":
    unittest.main()
