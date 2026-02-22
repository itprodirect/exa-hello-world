"""Tests for exa_kit.validators."""

import pytest

from exa_kit.validators import (
    validate_query,
    validate_urls,
    validate_num_results,
    validate_style,
)


# --- validate_query ---

def test_query_strips_whitespace():
    assert validate_query("  hello  ") == "hello"


def test_query_too_short():
    with pytest.raises(ValueError, match="at least 2"):
        validate_query("a")


def test_query_empty():
    with pytest.raises(ValueError, match="at least 2"):
        validate_query("  ")


def test_query_too_long():
    with pytest.raises(ValueError, match="at most 1000"):
        validate_query("x" * 1001)


def test_query_not_string():
    with pytest.raises(ValueError, match="must be a string"):
        validate_query(123)


def test_query_valid():
    assert validate_query("AI news") == "AI news"


# --- validate_urls ---

def test_urls_valid():
    urls = ["https://example.com", "http://test.org"]
    assert validate_urls(urls) == urls


def test_urls_empty_list():
    with pytest.raises(ValueError, match="non-empty"):
        validate_urls([])


def test_urls_not_list():
    with pytest.raises(ValueError, match="non-empty"):
        validate_urls("https://example.com")


def test_urls_too_many():
    with pytest.raises(ValueError, match="At most 10"):
        validate_urls([f"https://example.com/{i}" for i in range(11)])


def test_urls_bad_scheme():
    with pytest.raises(ValueError, match="Invalid URL"):
        validate_urls(["ftp://example.com"])


def test_urls_not_string():
    with pytest.raises(ValueError, match="Invalid URL"):
        validate_urls([123])


# --- validate_num_results ---

def test_num_results_clamp_low():
    assert validate_num_results(0) == 1
    assert validate_num_results(-5) == 1


def test_num_results_clamp_high():
    assert validate_num_results(50) == 10


def test_num_results_valid():
    assert validate_num_results(5) == 5


def test_num_results_max_override():
    assert validate_num_results(20, max_override=25) == 20
    assert validate_num_results(30, max_override=25) == 25


def test_num_results_not_int():
    with pytest.raises(ValueError, match="must be an integer"):
        validate_num_results(3.5)


# --- validate_style ---

def test_style_valid():
    assert validate_style("executive") == "executive"
    assert validate_style("bullets") == "bullets"
    assert validate_style("tweet") == "tweet"


def test_style_invalid():
    with pytest.raises(ValueError, match="Style must be one of"):
        validate_style("verbose")
