"""One answer that may use tools: ask the model, run requested tools, ask again."""
from app.agent.parser import parse_tool_request
from app.agent.tool_words import number_word
from app.tools.registry import TOOLS, WRITE_TOOLS, ToolError, run_tool

MAX_TOOL_CALLS = 3

TOOL_PROMPT = (
    f"You have {number_word(len(TOOLS))} tools. "
    "get_current_time: no argument, tells the current local date and time. "
    "calculate: argument is one arithmetic expression, e.g. TOOL: calculate 2 + 3 * 4. "
    "case_convert: argument is a style - snake, kebab, camel or title - a colon and some text, "
    "e.g. TOOL: case_convert snake: Hello World . "
    "read_project_file: argument is a path inside this project, e.g. TOOL: read_project_file README.md . "
    "word_count: argument is some text, e.g. TOOL: word_count good morning everyone. "
    "unit_convert: argument is a number, a unit, 'to' and a unit, e.g. TOOL: unit_convert 5 km to miles. "
    "date_diff: argument is two dates as YYYY-MM-DD, e.g. TOOL: date_diff 2026-11-27 to 2026-12-25. "
    "timezone_convert: argument is a date and time, 'in' the starting zone, 'to' "
    "the target zone, answers with the same moment there, "
    "e.g. TOOL: timezone_convert 2026-12-19 21:57 in Asia/Kolkata to UTC . "
    "percent_change: argument is an old and a new number, e.g. TOOL: percent_change 80 to 100. "
    "stats: argument is a list of numbers, e.g. TOOL: stats 4, 8, 15, 16 . "
    "base_convert: argument is a whole number, 'to' and a base, e.g. TOOL: base_convert 255 to hex . "
    "json_check: argument is a JSON text, e.g. TOOL: json_check {\"a\": 1} . "
    "json_format: argument is a JSON text, or 'minify' and then the JSON, answers with it "
    "tidied with two spaces of indent or squeezed onto one line, "
    "e.g. TOOL: json_format {\"a\": 1} . "
    "color_convert: argument is a hex colour or rgb(red, green, blue), answers with the "
    "other form, the HSL values and which text colour reads better on it, "
    "e.g. TOOL: color_convert #1f6feb . "
    "weekday_of_date: argument is a date as YYYY-MM-DD or the word today, answers with "
    "the weekday, the day of the year and the week, "
    "e.g. TOOL: weekday_of_date 2026-12-19 . "
    "slugify: argument is a title, e.g. TOOL: slugify Hello, World! . "
    "roman_numerals: argument is a whole number or a Roman numeral, "
    "e.g. TOOL: roman_numerals 1987 . "
    "extract_contacts: argument is some text, answers with the email addresses "
    "and links it contains, e.g. TOOL: extract_contacts write to a@b.com . "
    "sort_lines: argument is text with one item per line, answers with the lines "
    "sorted and repeats dropped, e.g. TOOL: sort_lines b, a on separate lines . "
    "dedupe_lines: argument is text with one item per line, answers with the lines "
    "in the order given and the repeats dropped, "
    "e.g. TOOL: dedupe_lines one item per line . "
    "regex_extract: argument is a pattern with no spaces, then a space, then the text "
    "to search, answers with the matches it found, "
    "e.g. TOOL: regex_extract \\d{4} paid on 2026-12-15 . "
    "base64_codec: argument is 'encode' or 'decode', then the text, answers with "
    "the base64 form or the text it decodes to, "
    "e.g. TOOL: base64_codec encode hello . "
    "hash_text: argument is some text, answers with its SHA-256 fingerprint, "
    "e.g. TOOL: hash_text hello world . "
    "url_parts: argument is a full URL, answers with its scheme, host, path and query keys "
    "without fetching it, e.g. TOOL: url_parts https://example.com/page?x=1 . "
    "word_frequency: argument is some text, answers with the five words it repeats most, "
    "e.g. TOOL: word_frequency the cat and the hat . "
    "duration_format: argument is a whole number of seconds, answers with "
    "hours, minutes and seconds, e.g. TOOL: duration_format 3725 . "
    "date_add: argument is a date, 'plus' or 'minus' and a number of days, "
    "e.g. TOOL: date_add 2026-12-13 plus 30 . "
    "ip_check: argument is an IPv4 or IPv6 address, answers whether it is valid and "
    "whether it is private, loopback or public, e.g. TOOL: ip_check 192.168.1.1 . "
    "list_notes: no argument, lists the notes saved so far, e.g. TOOL: list_notes . "
    "read_note: argument is a note name, reads back one saved note, e.g. TOOL: read_note ideas.md . "
    "save_note: argument is a note name ending in .md or .txt, a colon and the text, "
    "e.g. TOOL: save_note ideas.md: finish phase 4 . It saves a new note and never overwrites; "
    "the user must type yes before it runs. "
    "csv_to_json: argument is CSV text with the column names on the first line, "
    "answers with the rows as a JSON list, e.g. TOOL: csv_to_json name,age then Laya,21 . "
    "number_to_words: argument is a whole number, answers with it written in English "
    "words, e.g. TOOL: number_to_words 1234 . "
    "duration_parse: argument is a duration written with units, answers with the number "
    "of seconds, e.g. TOOL: duration_parse 1h30m . "
    "isbn_check: argument is an ISBN-10 or ISBN-13, answers whether its checksum holds "
    "and which length it read, e.g. TOOL: isbn_check 978-3-16-148410-0 . "
    "cron_explain: argument is a five-field cron line, answers with what each field means, "
    "e.g. TOOL: cron_explain 30 3 * * 1 . "
    "To use a tool, reply with exactly: TOOL: tool_name argument . Otherwise answer normally."
)


def answer_with_tools(chat_fn, messages, model, approve=None):
    """Return the final reply, chaining up to MAX_TOOL_CALLS tool calls.

    Each tool result goes back to the model, so one answer can combine several
    tools (for example read a file, then calculate with its contents). After
    the cap the model is told to answer with what it has, which stops endless
    tool loops without crashing the chat.

    A tool in WRITE_TOOLS runs only if approve(name, argument) returns True.
    With no approve function, every write is declined.
    """
    conversation = list(messages)
    for _ in range(MAX_TOOL_CALLS):
        reply = chat_fn(conversation, model=model)
        request = parse_tool_request(reply)
        if request is None:
            return reply
        name, argument = request
        try:
            if name in WRITE_TOOLS and not (approve and approve(name, argument)):
                result = "The user declined, so nothing was changed"
            else:
                result = run_tool(name, argument)
        except ToolError as exc:
            result = f"Tool error: {exc}"
        conversation = conversation + [
            {"role": "assistant", "content": reply},
            {"role": "user", "content": f"Tool result: {result}."},
        ]
    conversation = conversation + [
        {"role": "user", "content": (
            "You have reached the tool limit for this answer. "
            "Answer my question now using the tool results above, "
            "without requesting more tools."
        )},
    ]
    final = chat_fn(conversation, model=model)
    if parse_tool_request(final) is not None:
        return (
            "I reached my tool limit for this answer and could not finish. "
            "Please ask again in a simpler way."
        )
    return final
