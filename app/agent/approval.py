"""Ask the user before a tool that changes something is allowed to run."""


def ask_approval(name, argument, input_fn=input, output_fn=print):
    """Show what the agent wants to do. Only a typed 'yes' allows it."""
    shown = (argument or "").strip()
    if len(shown) > 200:
        shown = shown[:200] + "..."
    output_fn(f"AgentForge wants to run '{name}' with: {shown}")
    try:
        answer = input_fn("Type yes to allow, anything else cancels: ")
    except EOFError:
        return False
    return answer.strip().lower() == "yes"
