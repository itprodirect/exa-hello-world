"""Tests for exa_kit.cost."""

import pytest

from exa_kit.cost import (
    estimate_cost,
    get_session_total,
    reset_session_total,
    add_to_session,
    log_request,
    COST_PER_SEARCH,
    COST_PER_CONTENTS,
    COST_PER_FIND_SIMILAR,
    COST_PER_ANSWER,
)


@pytest.fixture(autouse=True)
def _reset():
    reset_session_total()
    yield
    reset_session_total()


def test_estimate_cost_search():
    assert estimate_cost("search", 3) == pytest.approx(COST_PER_SEARCH * 3)


def test_estimate_cost_contents():
    assert estimate_cost("contents", 5) == pytest.approx(COST_PER_CONTENTS * 5)


def test_estimate_cost_find_similar():
    assert estimate_cost("find_similar", 1) == pytest.approx(COST_PER_FIND_SIMILAR)


def test_estimate_cost_answer():
    assert estimate_cost("answer", 5) == pytest.approx(COST_PER_ANSWER * 5)


def test_estimate_cost_unknown_method():
    assert estimate_cost("unknown", 10) == 0.0


def test_estimate_cost_zero_results():
    assert estimate_cost("search", 0) == pytest.approx(COST_PER_SEARCH)


def test_session_total_starts_zero():
    assert get_session_total() == 0.0


def test_add_to_session():
    add_to_session(0.01)
    add_to_session(0.02)
    assert get_session_total() == pytest.approx(0.03)


def test_reset_session_total():
    add_to_session(0.1)
    reset_session_total()
    assert get_session_total() == 0.0


def test_budget_warning(capsys):
    add_to_session(0.60)
    captured = capsys.readouterr()
    assert "WARNING" in captured.err
    assert "0.600" in captured.err


def test_no_warning_below_threshold(capsys):
    add_to_session(0.01)
    captured = capsys.readouterr()
    assert "WARNING" not in captured.err


def test_log_request_output(capsys):
    add_to_session(0.003)
    log_request("search", 3, 0.003, request_id="abc123")
    captured = capsys.readouterr()
    assert "search" in captured.err
    assert "abc123" in captured.err
    assert "$0.0030" in captured.err
