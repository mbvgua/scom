"""Unit tests for the Jinja2 helpers in src/utils/jinja2.py."""

import pytest
from markupsafe import Markup

from src.utils.jinja2 import calculate_reading_time, format_markdown_to_html


@pytest.mark.parametrize(
    ("word_count", "expected_minutes"),
    [
        (0, 1),  # empty content still reads as one minute
        (1, 1),
        (200, 1),  # exactly one minute at 200 wpm
        (201, 2),  # rounds up, never down
        (1_000, 5),
    ],
)
def test_calculate_reading_time(word_count, expected_minutes):
    text = "word " * word_count

    assert calculate_reading_time(text) == expected_minutes


def test_calculate_reading_time_ignores_extra_whitespace():
    text = "  one   two\n\tthree  "

    assert calculate_reading_time(text) == 1


def test_format_markdown_to_html_renders_markdown():
    html = format_markdown_to_html("# Hello\n\nSome **bold** text.")

    # the toc extension adds an id, so match the tag and its text separately
    assert "<h1" in html
    assert "Hello</h1>" in html
    assert "<strong>bold</strong>" in html


def test_format_markdown_to_html_returns_safe_markup():
    html = format_markdown_to_html("plain text")

    assert isinstance(html, Markup)
    assert str(html) == "<p>plain text</p>"


def test_format_markdown_to_html_wraps_tables_in_scrollable_container():
    markdown_table = "| Name | Age |\n| --- | --- |\n| Ada | 36 |"

    html = format_markdown_to_html(markdown_table)

    assert '<div class="my-6 overflow-x-auto rounded-xl border border-stone-200">' in html
    assert html.count("<table") == 1
    assert html.count("</table></div>") == 1
