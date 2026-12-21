"""Registry of tools the agent may use. Only names listed here can ever run."""
from app.tools.base64_codec import base64_codec
from app.tools.base_convert import base_convert
from app.tools.calculator import calculate
from app.tools.case_convert import case_convert
from app.tools.color_convert import color_convert
from app.tools.cron_explain import cron_explain
from app.tools.csv_to_json import csv_to_json
from app.tools.clock import get_current_time
from app.tools.date_add import date_add
from app.tools.dedupe_lines import dedupe_lines
from app.tools.date_diff import date_diff
from app.tools.timezone_convert import timezone_convert
from app.tools.duration_format import duration_format
from app.tools.duration_parse import duration_parse
from app.tools.extract_contacts import extract_contacts
from app.tools.hash_text import hash_text
from app.tools.ip_check import ip_check
from app.tools.isbn_check import isbn_check
from app.tools.json_check import json_check
from app.tools.json_format import json_format
from app.tools.percent_change import percent_change
from app.tools.regex_extract import regex_extract
from app.tools.roman_numerals import roman_numerals
from app.tools.slugify import slugify
from app.tools.sort_lines import sort_lines
from app.tools.stats import stats
from app.tools.note_lister import list_notes
from app.tools.number_to_words import number_to_words
from app.tools.note_reader import read_note
from app.tools.note_writer import save_note
from app.tools.file_reader import FileReadError, read_project_file
from app.tools.unit_convert import unit_convert
from app.tools.url_parts import url_parts
from app.tools.word_count import word_count
from app.tools.word_frequency import word_frequency
from app.tools.weekday_of_date import weekday_of_date


# Tools that change something. They only run after the user types yes.
WRITE_TOOLS = frozenset({"save_note"})


class ToolError(Exception):
    """Raised when a requested tool does not exist."""


def _clock(_argument=None):
    return get_current_time()


TOOLS = {
    "get_current_time": _clock,
    "calculate": calculate,
    "case_convert": case_convert,
    "read_project_file": read_project_file,
    "word_count": word_count,
    "word_frequency": word_frequency,
    "unit_convert": unit_convert,
    "date_diff": date_diff,
    "duration_format": duration_format,
    "date_add": date_add,
    "weekday_of_date": weekday_of_date,
    "timezone_convert": timezone_convert,
    "percent_change": percent_change,
    "stats": stats,
    "base_convert": base_convert,
    "json_check": json_check,
    "json_format": json_format,
    "ip_check": ip_check,
    "url_parts": url_parts,
    "hash_text": hash_text,
    "base64_codec": base64_codec,
    "color_convert": color_convert,
    "slugify": slugify,
    "roman_numerals": roman_numerals,
    "extract_contacts": extract_contacts,
    "sort_lines": sort_lines,
    "dedupe_lines": dedupe_lines,
    "regex_extract": regex_extract,
    "list_notes": list_notes,
    "read_note": read_note,
    "save_note": save_note,
    "csv_to_json": csv_to_json,
    "number_to_words": number_to_words,
    "duration_parse": duration_parse,
    "isbn_check": isbn_check,
    "cron_explain": cron_explain,
}


def run_tool(name, argument=None):
    """Run a registered tool by name and return its text result.

    A refused file read becomes a text result (not a crash), so the model can
    explain the refusal to the user.
    """
    tool = TOOLS.get(name)
    if tool is None:
        raise ToolError(f"Unknown tool: {name}")
    try:
        return tool(argument)
    except FileReadError as exc:
        return f"File tool: {exc}"
