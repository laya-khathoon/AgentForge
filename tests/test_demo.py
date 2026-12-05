"""Offline tests for the demo script's moving parts (no Ollama needed)."""
import contextlib
import io
import unittest
from unittest.mock import Mock, patch

from scripts import demo


class DemoCheckTests(unittest.TestCase):
    @patch("scripts.demo.urlopen")
    def test_check_ollama_true_and_false(self, open_url):
        open_url.return_value.__enter__.return_value = object()
        self.assertTrue(demo.check_ollama())
        open_url.side_effect = OSError("down")
        self.assertFalse(demo.check_ollama())

    def test_tags_url_follows_the_chat_url(self):
        with patch("scripts.demo.chat_url",
                   return_value="http://example:1/api/chat"):
            self.assertEqual(demo.ollama_tags_url(), "http://example:1/api/tags")


class DemoTurnTests(unittest.TestCase):
    def test_run_turn_updates_history(self):
        responder = Mock(return_value="It is noon.")
        history = [{"role": "system", "content": "s"}]
        with patch("scripts.demo.chat", responder):
            with contextlib.redirect_stdout(io.StringIO()):
                demo.run_turn(history, "Time?", "m")
        self.assertEqual([m["role"] for m in history],
                         ["system", "user", "assistant"])
        self.assertEqual(history[-1]["content"], "It is noon.")


if __name__ == "__main__":
    unittest.main()
