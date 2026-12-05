"""Offline tests for the planner: parsing, step walking, and fallbacks."""
import unittest
from unittest.mock import Mock

from app.agent.planner import MAX_PLAN_STEPS, make_plan, parse_plan, run_plan


class ParsePlanTests(unittest.TestCase):
    def test_numbered_lines_become_steps(self):
        reply = "1. Read the README\n2. Count its words\n3. Report the total"
        self.assertEqual(parse_plan(reply),
                         ["Read the README", "Count its words", "Report the total"])

    def test_other_line_shapes_and_extra_text(self):
        reply = ("Here is the plan:\n"
                 "1) First thing\n"
                 "2. Second thing\n"
                 "3: Third thing\n"
                 "Hope that helps!")
        self.assertEqual(parse_plan(reply),
                         ["First thing", "Second thing", "Third thing"])

    def test_no_numbered_lines_gives_empty_list(self):
        self.assertEqual(parse_plan("Just a normal answer."), [])
        self.assertEqual(parse_plan(""), [])
        self.assertEqual(parse_plan(None), [])

    def test_plans_are_capped(self):
        reply = "\n".join(f"{i}. Step {i}" for i in range(1, MAX_PLAN_STEPS + 3))
        self.assertEqual(len(parse_plan(reply)), MAX_PLAN_STEPS)


class MakePlanTests(unittest.TestCase):
    def test_asks_for_a_numbered_plan_and_parses_it(self):
        fake = Mock(return_value="1. Do one\n2. Do two")
        steps = make_plan(fake, "Summarise the README", "m")
        self.assertEqual(steps, ["Do one", "Do two"])
        prompt = fake.call_args.args[0][0]["content"]
        self.assertIn("numbered lines", prompt)
        self.assertEqual(fake.call_args.kwargs["model"], "m")


class RunPlanTests(unittest.TestCase):
    def test_walks_each_step_and_combines_results(self):
        fake = Mock(side_effect=[
            "1. Read the file\n2. Sum the numbers",  # the plan
            "TOOL: word_count ten words here ok", "Read it.",  # step 1
            "TOOL: calculate 1 + 2", "Sum is 3.",  # step 2
            "All done.",  # final combined answer
        ])
        progress = []
        answer = run_plan(fake, "Read and sum", "m", progress_fn=progress.append)
        self.assertEqual(answer, "All done.")
        self.assertIn("Plan:", progress)
        self.assertIn("  1. Read the file", progress)
        self.assertTrue(any(line.startswith("Step 1 of 2") for line in progress))
        final_prompt = fake.call_args.args[0][-1]["content"]
        self.assertIn("Read it.", final_prompt)
        self.assertIn("Sum is 3.", final_prompt)

    def test_falls_back_to_a_normal_answer_without_a_plan(self):
        fake = Mock(side_effect=["I cannot plan that.", "Plain answer."])
        progress = []
        answer = run_plan(fake, "Hello", "m", progress_fn=progress.append)
        self.assertEqual(answer, "Plain answer.")
        self.assertNotIn("Plan:", progress)

    def test_write_inside_a_step_still_needs_approval(self):
        decline = Mock(return_value=False)
        fake = Mock(side_effect=[
            "1. Save the idea",  # the plan
            "TOOL: save_note a.md: hi", "Could not save.",  # the step
            "Nothing was saved.",  # the final answer
        ])
        answer = run_plan(fake, "Save my idea", "m", approve=decline,
                          progress_fn=lambda _line: None)
        self.assertEqual(answer, "Nothing was saved.")
        decline.assert_called_once()
        self.assertEqual(decline.call_args.args[0], "save_note")
        step_followup = fake.call_args_list[2].args[0][-1]["content"]
        self.assertIn("declined", step_followup)


if __name__ == "__main__":
    unittest.main()
