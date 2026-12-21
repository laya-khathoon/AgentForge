"""csv_to_json: headers, repeats, ragged rows and the exact JSON it returns."""
from app.tools.csv_to_json import csv_to_json


def test_two_rows_become_two_objects():
    assert csv_to_json("name,age\nLaya,21\nSam,30") == (
        "2 rows as JSON:\n"
        '[\n  {\n    "name": "Laya",\n    "age": "21"\n  },\n'
        '  {\n    "name": "Sam",\n    "age": "30"\n  }\n]'
    )


def test_one_row_is_written_in_the_singular():
    assert csv_to_json("a,b\n1,2").startswith("1 row as JSON:")


def test_spaces_around_cells_are_trimmed():
    assert '"a": "1"' in csv_to_json("  a , b \n 1 , 2 ")


def test_a_quoted_cell_keeps_its_comma():
    assert '"a": "x, y"' in csv_to_json('a,b\n"x, y",2')


def test_a_header_on_its_own_says_there_is_nothing_to_convert():
    assert csv_to_json("a,b") == (
        "Only a header of 2 columns and no data rows to convert"
    )


def test_a_repeated_column_name_is_refused():
    assert csv_to_json("a,a\n1,2") == (
        "The first line repeats a column name; each column needs its own name"
    )


def test_an_empty_column_name_is_refused():
    assert csv_to_json("a,\n1,2") == (
        "The first line has an empty column name; name every column"
    )


def test_a_short_row_names_the_line_and_both_counts():
    assert csv_to_json("a,b\n1,2,3") == "Line 2 has 3 cells but the header has 2"


def test_empty_text_asks_for_csv():
    assert csv_to_json("") == (
        "No CSV given. Try two lines like: name,age then Laya,21"
    )


def test_blank_lines_between_rows_are_ignored():
    assert csv_to_json("a\n1\n\n2").startswith("2 rows as JSON:")


def test_a_non_string_argument_is_refused():
    assert csv_to_json(42) == "Cannot read CSV: paste the CSV text"


def test_too_many_rows_is_refused():
    text = "a\n" + "\n".join(str(number) for number in range(60))
    assert csv_to_json(text) == "Too many rows (limit 50)"
