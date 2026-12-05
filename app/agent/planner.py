"""Break a bigger request into steps, show the plan, and walk it with tools.

The model's plan is data: numbered text lines, never code to run. Each step
then goes through the same tool-using answer loop as a normal message, so
every write still needs the user's typed yes.
"""
import re

from app.agent.tool_chat import answer_with_tools

MAX_PLAN_STEPS = 5

PLAN_PROMPT = (
    "Break the user's request into at most {max_steps} small steps. "
    "Reply with only numbered lines, one step per line, like:\n"
    "1. First step\n"
    "2. Second step\n"
    "No introduction, no explanation, no code. The steps are text a person reads."
)

_STEP_LINE = re.compile(r"^\s*\d+\s*[\).\:-]\s*(.+?)\s*$")


def parse_plan(reply):
    """Return the list of step texts from the model's numbered reply.

    Lines that are not numbered steps are ignored. Returns an empty list when
    the model did not produce a numbered plan, so the caller can fall back to
    a normal answer. Plans are capped at MAX_PLAN_STEPS steps.
    """
    steps = []
    for line in (reply or "").splitlines():
        match = _STEP_LINE.match(line)
        if match:
            steps.append(match.group(1))
    return steps[:MAX_PLAN_STEPS]


def make_plan(chat_fn, request, model):
    """Ask the model for a numbered plan for the request. Return step texts.

    Returns an empty list when the model's reply has no numbered lines.
    """
    messages = [
        {"role": "system", "content": PLAN_PROMPT.format(max_steps=MAX_PLAN_STEPS)},
        {"role": "user", "content": request},
    ]
    reply = chat_fn(messages, model=model)
    return parse_plan(reply)


def run_plan(chat_fn, request, model, approve=None, progress_fn=None):
    """Plan the request, then answer step by step with the normal tool loop.

    progress_fn(text) is called with human-readable progress lines (the plan
    itself, then each finished step's short result); it defaults to print.
    Returns the final combined answer. Falls back to one normal answer when
    the model cannot produce a numbered plan.

    approve works exactly as in answer_with_tools, so a write inside any step
    still needs the user's typed yes before it runs.
    """
    if progress_fn is None:
        progress_fn = print
    steps = make_plan(chat_fn, request, model)
    if not steps:
        return answer_with_tools(
            chat_fn, [{"role": "user", "content": request}], model, approve=approve)

    progress_fn("Plan:")
    for index, step in enumerate(steps, start=1):
        progress_fn(f"  {index}. {step}")

    results = []
    for index, step in enumerate(steps, start=1):
        progress_fn(f"Step {index} of {len(steps)}: {step}")
        step_messages = [
            {"role": "system", "content": (
                "You are completing one step of a plan. "
                f"The full request is: {request} "
                f"The plan is: {'; '.join(steps)}. "
                "Complete only this step. Use your tools when they help. "
                "Answer briefly with what you found or did."
            )},
            {"role": "user", "content": step},
        ]
        result = answer_with_tools(chat_fn, step_messages, model, approve=approve)
        results.append((step, result))

    summary = "\n".join(
        f"Step {index} ({step}): {result}"
        for index, (step, result) in enumerate(results, start=1)
    )
    final_messages = [
        {"role": "system", "content": (
            "The user's request was handled as a plan, and every step is done. "
            "Combine the step results into one clear final answer for the user. "
            "Do not invent results; use only what the steps report."
        )},
        {"role": "user", "content": (
            f"Request: {request}\n\nStep results:\n{summary}\n\nFinal answer:"
        )},
    ]
    return chat_fn(final_messages, model=model)
