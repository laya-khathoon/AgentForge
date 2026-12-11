"""Edge cases for the slugify tool: accents, symbols and very long input."""
from app.tools.slugify import slugify


def test_plain_title_becomes_hyphenated_slug():
    assert slugify("Hello, World!") == "Slug: hello-world"


def test_accents_are_folded_to_plain_letters():
    assert slugify("Caf\u00e9 au lait") == "Slug: cafe-au-lait"


def test_symbols_only_gives_a_clear_message():
    assert slugify("!!!") == "Nothing left to make a slug from (only symbols?)"


def test_non_text_input_is_refused():
    assert slugify(42) == "Cannot make a slug: give some text"


def test_blank_input_asks_for_text():
    assert slugify("   ") == "No text given. Try something like: Hello, World!"


def test_input_over_the_limit_is_refused():
    assert slugify("a" * 201) == "Input too long (limit 200 characters)"


def test_long_titles_are_cut_to_the_slug_limit():
    slug = slugify(" ".join(["word"] * 40))[len("Slug: "):]
    assert len(slug) <= 60
    assert not slug.endswith("-")
    assert slug == slug.lower()
