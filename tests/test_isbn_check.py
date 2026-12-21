"""isbn_check: both lengths, the X check digit and the two ways to be wrong."""
from app.tools.isbn_check import isbn_check


def test_a_valid_isbn_13():
    assert isbn_check("978-3-16-148410-0") == (
        "978-3-16-148410-0 is a valid ISBN-13 (check digit 0)"
    )


def test_a_valid_isbn_10():
    assert isbn_check("0-306-40615-2") == (
        "0-306-40615-2 is a valid ISBN-10 (checksum 2)"
    )


def test_the_x_check_digit_is_valid():
    assert isbn_check("0-8044-2957-X") == (
        "0-8044-2957-X is a valid ISBN-10 (checksum X)"
    )


def test_a_wrong_isbn_13_check_digit_names_the_right_one():
    assert isbn_check("978-3-16-148410-1") == (
        "978-3-16-148410-1 is not a valid ISBN-13: the check digit should be 0, not 1"
    )


def test_a_wrong_isbn_10_checksum_is_refused():
    assert isbn_check("0-306-40615-3") == (
        "0-306-40615-3 is not a valid ISBN-10: the checksum does not match"
    )


def test_a_number_that_does_not_start_with_978_or_979_is_refused():
    assert isbn_check("1234567890123") == "An ISBN-13 starts with 978 or 979"


def test_an_isbn_13_with_a_letter_is_refused():
    assert isbn_check("97831614841a0") == "An ISBN-13 is thirteen digits"


def test_an_isbn_10_with_a_letter_in_the_body_is_refused():
    assert isbn_check("03064061a2") == (
        "An ISBN-10 is nine digits and then a digit or X"
    )


def test_the_wrong_length_is_counted():
    assert isbn_check("abc") == (
        "3 characters is neither an ISBN-10 nor an ISBN-13; give ten or thirteen digits"
    )


def test_spaces_are_ignored():
    assert isbn_check("978 3 16 148410 0").startswith("978 3 16 148410 0 is a valid ISBN-13")


def test_no_argument_asks_for_one():
    assert isbn_check("") == "No ISBN given. Try something like: 978-3-16-148410-0"


def test_a_non_string_argument_is_refused():
    assert isbn_check(9783161484100) == "Cannot read an ISBN: give the number as text"
