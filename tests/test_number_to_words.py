"""number_to_words: the scales, the hyphen, the comma and every refusal."""
from app.tools.number_to_words import number_to_words


def test_a_four_digit_number():
    assert number_to_words("1234") == (
        "one thousand, two hundred and thirty-four"
    )


def test_zero_is_a_word():
    assert number_to_words("0") == "zero"


def test_a_number_below_twenty_is_one_word():
    assert number_to_words("13") == "thirteen"


def test_the_tens_join_with_a_hyphen():
    assert number_to_words("21") == "twenty-one"


def test_a_round_hundred_has_no_and():
    assert number_to_words("100") == "one hundred"


def test_a_hundred_and_one_uses_and():
    assert number_to_words("101") == "one hundred and one"


def test_a_million_uses_its_scale_word():
    assert number_to_words("1000000") == "one million"


def test_a_billion_mixes_three_scales():
    assert number_to_words("1234567890") == (
        "one billion, two hundred and thirty-four million, "
        "five hundred and sixty-seven thousand, eight hundred and ninety"
    )


def test_a_negative_number_starts_with_minus():
    assert number_to_words("-42") == "minus forty-two"


def test_commas_and_underscores_are_accepted():
    assert number_to_words("1,234") == number_to_words("1234")
    assert number_to_words("1_000") == "one thousand"


def test_a_decimal_is_refused():
    assert number_to_words("12.5") == "Not a whole number: 12.5"


def test_no_number_asks_for_one():
    assert number_to_words("") == "No number given. Try something like: 1234"


def test_a_non_string_argument_is_refused():
    assert number_to_words(1234) == "Cannot read a number: give a whole number like 1234"


def test_a_number_too_large_is_refused():
    assert number_to_words("9" * 16) == "Too large (limit 1,000,000,000,000,000)"
