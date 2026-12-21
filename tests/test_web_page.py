"""The web page itself: what it shows and how it is described to a screen reader."""
import os
import unittest
from unittest.mock import patch

from app.web import HOSTED_SUBTITLE, LOCAL_SUBTITLE, page_html


class WebPageTests(unittest.TestCase):
    def test_page_names_the_app_and_the_commands(self):
        page = page_html()
        self.assertIn("<title>AgentForge</title>", page)
        self.assertIn("/tools", page)
        self.assertIn("/plan", page)
        self.assertIn("/reset", page)

    def test_local_run_says_nothing_leaves_the_machine(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIn(LOCAL_SUBTITLE, page_html())

    def test_hosted_run_says_messages_go_to_the_model_api(self):
        with patch.dict(os.environ, {"AGENTFORGE_BACKEND": "openai",
                                     "OPENAI_API_KEY": "test-key"}, clear=False):
            page = page_html()
        self.assertIn(HOSTED_SUBTITLE, page)
        self.assertNotIn(LOCAL_SUBTITLE, page)

    def test_conversation_log_is_announced_to_screen_readers(self):
        page = page_html()
        self.assertIn('role="log"', page)
        self.assertIn('aria-live="polite"', page)

    def test_each_reply_can_be_copied_with_one_button(self):
        page = page_html()
        self.assertIn("setAttribute('aria-label', 'Copy reply')", page)
        self.assertIn("navigator.clipboard.writeText", page)

    def test_text_box_has_a_label(self):
        self.assertIn('<label class="sr" for="t">', page_html())

    def test_example_commands_are_buttons_not_links(self):
        page = page_html()
        self.assertIn('class="chip" type="button"', page)

    def test_light_theme_and_reduced_motion_are_respected(self):
        page = page_html()
        self.assertIn("prefers-color-scheme: light", page)
        self.assertIn("prefers-reduced-motion: reduce", page)

    def test_no_placeholder_subtitle_is_left(self):
        self.assertNotIn("__SUBTITLE__", page_html())

    def test_empty_conversation_shows_a_starter_hint(self):
        self.assertIn("Ask a question, or pick a starter below.", page_html())

    def test_the_header_stays_visible_while_the_log_scrolls(self):
        self.assertIn("position:sticky", page_html())

    def test_the_text_box_shows_a_focus_ring(self):
        self.assertIn("textarea:focus", page_html())


if __name__ == "__main__":
    unittest.main()
