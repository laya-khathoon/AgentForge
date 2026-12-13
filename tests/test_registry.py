"""Offline tests for the tool registry."""
import unittest

from app.tools.registry import TOOLS, WRITE_TOOLS, ToolError, run_tool


class RegistryTests(unittest.TestCase):
    def test_clock_is_registered_and_runs(self):
        self.assertIn("get_current_time", TOOLS)
        self.assertIsInstance(run_tool("get_current_time"), str)

    def test_word_count_is_registered_and_runs(self):
        self.assertIn("word_count", TOOLS)
        self.assertEqual(run_tool("word_count", "one two"), "2 words, 1 lines, 7 characters")

    def test_unit_convert_is_registered_and_runs(self):
        self.assertIn("unit_convert", TOOLS)
        self.assertEqual(run_tool("unit_convert", "1 km to m"), "1 km = 1000 m")

    def test_date_diff_is_registered_and_runs(self):
        self.assertIn("date_diff", TOOLS)
        self.assertIn("1 day later", run_tool("date_diff", "2026-01-01 to 2026-01-02"))

    def test_percent_change_is_registered_and_runs(self):
        self.assertIn("percent_change", TOOLS)
        self.assertIn("10% increase", run_tool("percent_change", "10 to 11"))

    def test_save_note_is_registered_as_a_write_tool(self):
        self.assertIn("save_note", TOOLS)
        self.assertEqual(WRITE_TOOLS, frozenset({"save_note"}))
        self.assertTrue(WRITE_TOOLS <= set(TOOLS))

    def test_word_frequency_is_registered_and_runs(self):
        self.assertIn("word_frequency", TOOLS)
        self.assertIn("the 2", run_tool("word_frequency", "the cat and the hat"))

    def test_date_add_is_registered_and_runs(self):
        self.assertIn("date_add", TOOLS)
        self.assertIn("2027-01-12", run_tool("date_add", "2026-12-13 plus 30"))

    def test_ip_check_is_registered_and_runs(self):
        self.assertIn("ip_check", TOOLS)
        self.assertEqual(run_tool("ip_check", "10.0.0.1"),
                         "10.0.0.1 is a valid IPv4 address (private)")

    def test_unknown_tool_is_refused(self):
        with self.assertRaises(ToolError):
            run_tool("delete_everything")

    def test_list_notes_is_registered_and_not_a_write_tool(self):
        from app.tools.registry import WRITE_TOOLS
        self.assertIn("list_notes", TOOLS)
        self.assertNotIn("list_notes", WRITE_TOOLS)


if __name__ == "__main__":
    unittest.main()
