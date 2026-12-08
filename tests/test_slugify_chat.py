"""slugify used through the parser and through the chat loop."""
import unittest
from unittest.mock import Mock

from app.agent.parser import parse_tool_request
from app.agent.tool_chat import TOOL_PROMPT, answer_with_tools
from app.tools.registry import TOOLS, run_tool


class SlugifyChatTests(unittest.TestCase):
    def test_tool_is_registered(self):
        self.assertIn("slugify", TOOLS)

    def test_prompt_mentions_the_tool(self):
        self.assertIn("slugify", TOOL_PROMPT)

    def test_request_is_parsed_and_run(self):
        name, argument = parse_tool_request("TOOL: slugify Hello, World!")
        self.assertEqual(run_tool(name, argument), "Slug: hello-world")

    def test_chat_feeds_the_result_back(self):
        chat_fn = Mock(side_effect=["TOOL: slugify My First Post", "Use my-first-post."])
        reply = answer_with_tools(chat_fn, [{"role": "user", "content": "slug for My First Post?"}], "m")
        self.assertEqual(reply, "Use my-first-post.")
        self.assertIn("Slug: my-first-post", chat_fn.call_args_list[1][0][0][-1]["content"])


if __name__ == "__main__":
    unittest.main()
