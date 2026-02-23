"""Tests for exa_kit.formatters."""

import json

import pytest

from exa_kit.formatters import (
    format_search_markdown,
    format_note_markdown,
    format_json,
    format_cost_footer,
)
from exa_kit.cost import reset_session_total, add_to_session


@pytest.fixture(autouse=True)
def _reset():
    reset_session_total()
    yield
    reset_session_total()


MOCK_SEARCH = {
    "results": [
        {"title": "Page One", "url": "https://example.com/1", "highlights": ["This is a highlight."], "score": 0.9},
        {"title": "Page Two", "url": "https://example.com/2", "highlights": [], "score": 0.8},
    ],
    "cost": {"estimated": 0.003},
}

MOCK_ANSWER = {
    "answer": "Claude is an AI assistant made by Anthropic. It is helpful and safe.",
    "citations": [
        {"title": "Anthropic", "url": "https://anthropic.com", "highlight": "AI safety company"},
        {"title": "Claude Docs", "url": "https://docs.anthropic.com", "highlight": "documentation"},
    ],
    "cost": {"estimated": 0.025},
}


def test_search_markdown_numbered():
    md = format_search_markdown(MOCK_SEARCH)
    assert "1." in md
    assert "**Page One**" in md
    assert "https://example.com/1" in md
    assert "> This is a highlight." in md


def test_search_markdown_no_highlights():
    md = format_search_markdown(MOCK_SEARCH)
    # Page Two has no highlights — should not have a > line for it
    lines = md.split("\n")
    page_two_idx = next(i for i, l in enumerate(lines) if "Page Two" in l)
    # next non-empty line should NOT start with >
    remaining = [l for l in lines[page_two_idx + 1:] if l.strip()]
    if remaining:
        assert not remaining[0].strip().startswith(">")


def test_note_executive_style():
    md = format_note_markdown(MOCK_ANSWER, style="executive")
    assert "# Research Brief" in md
    assert "Claude is an AI" in md
    assert "### Sources" in md
    assert "[Anthropic]" in md


def test_note_bullets_style():
    md = format_note_markdown(MOCK_ANSWER, style="bullets")
    assert "# Research Brief" in md
    assert md.count("- ") >= 1
    assert "### Sources" in md


def test_note_tweet_style():
    md = format_note_markdown(MOCK_ANSWER, style="tweet")
    assert len(md) <= 280
    assert "anthropic.com" in md


def test_format_json_parseable():
    out = format_json(MOCK_SEARCH)
    parsed = json.loads(out)
    assert parsed["results"][0]["title"] == "Page One"


def test_cost_footer_format():
    add_to_session(0.015)
    footer = format_cost_footer({"estimated": 0.003, "total": 0.003})
    assert "$0.003" in footer
    assert "Session total: $0.015" in footer
