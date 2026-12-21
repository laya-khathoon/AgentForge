"""Thirty-second AgentForge tool: turn CSV text into JSON rows.

Argument format: the CSV text itself, the first line holding the column names,
for example `name,age` and then `Laya,21`. The answer is a JSON list of objects,
one per data row. Only the standard library is used.
"""

from __future__ import annotations

import csv
import io
import json

_MAX_INPUT_CHARS = 20000
_MAX_ROWS = 50
_MAX_OUTPUT_CHARS = 4000


def csv_to_json(argument: str | None = None) -> str:
    """Return the CSV rows as a JSON list, or a sentence saying what is wrong."""
    if argument is not None and not isinstance(argument, str):
        return "Cannot read CSV: paste the CSV text"
    if not argument or not argument.strip():
        return "No CSV given. Try two lines like: name,age then Laya,21"
    if len(argument) > _MAX_INPUT_CHARS:
        return f"Input too long (limit {_MAX_INPUT_CHARS} characters)"

    reader = csv.reader(io.StringIO(argument.strip()))
    rows = [row for row in reader if any(cell.strip() for cell in row)]
    if not rows:
        return "No rows found in that CSV"

    header = [cell.strip() for cell in rows[0]]
    if len(set(header)) != len(header):
        return "The first line repeats a column name; each column needs its own name"
    if not all(header):
        return "The first line has an empty column name; name every column"
    if len(rows) == 1:
        return (f"Only a header of {len(header)} column"
                f"{'' if len(header) == 1 else 's'} and no data rows to convert")

    data = rows[1:]
    if len(data) > _MAX_ROWS:
        return f"Too many rows (limit {_MAX_ROWS})"

    objects = []
    for number, row in enumerate(data, start=2):
        if len(row) != len(header):
            return (f"Line {number} has {len(row)} cell"
                    f"{'' if len(row) == 1 else 's'} but the header has {len(header)}")
        objects.append({name: value.strip() for name, value in zip(header, row)})

    text = json.dumps(objects, indent=2, ensure_ascii=False)
    if len(text) > _MAX_OUTPUT_CHARS:
        return f"Output too long (limit {_MAX_OUTPUT_CHARS} characters); convert fewer rows"
    rows_word = "row" if len(objects) == 1 else "rows"
    return f"{len(objects)} {rows_word} as JSON:\n{text}"
