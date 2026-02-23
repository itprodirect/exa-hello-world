"""Tests for exa_kit.cache."""

import json
from unittest import mock

import pytest

from exa_kit import cache as cache_mod
from exa_kit.cache import _make_key, cache_get, cache_set, cache_clear, cached_call


@pytest.fixture(autouse=True)
def use_tmp_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(cache_mod, "CACHE_DIR", tmp_path)


MOCK_DATA = {"results": [{"title": "Test", "url": "https://example.com"}], "cost": {"estimated": 0.003}}


def test_set_and_get_roundtrip():
    cache_set("testkey", MOCK_DATA)
    result = cache_get("testkey")
    assert result == MOCK_DATA


def test_get_missing_returns_none():
    assert cache_get("nonexistent") is None


def test_expired_entry_returns_none():
    cache_set("expired", MOCK_DATA, ttl_hours=0)
    result = cache_get("expired")
    assert result is None


def test_clear_returns_count():
    cache_set("a", {"x": 1})
    cache_set("b", {"y": 2})
    count = cache_clear()
    assert count == 2
    assert cache_get("a") is None


def test_clear_empty_returns_zero():
    assert cache_clear() == 0


def test_key_deterministic():
    k1 = _make_key("search", "hello", {"n": 3})
    k2 = _make_key("search", "hello", {"n": 3})
    assert k1 == k2


def test_key_differs_for_different_inputs():
    k1 = _make_key("search", "hello", {"n": 3})
    k2 = _make_key("search", "world", {"n": 3})
    k3 = _make_key("contents", "hello", {"n": 3})
    assert k1 != k2
    assert k1 != k3


def test_cached_call_miss_then_hit(capsys):
    call_count = 0

    def api_fn():
        nonlocal call_count
        call_count += 1
        return MOCK_DATA

    result1, was_cached1 = cached_call("search", "test query", {"n": 3}, api_fn)
    assert result1 == MOCK_DATA
    assert was_cached1 is False
    assert call_count == 1

    result2, was_cached2 = cached_call("search", "test query", {"n": 3}, api_fn)
    assert result2 == MOCK_DATA
    assert was_cached2 is True
    assert call_count == 1  # api_fn not called again

    captured = capsys.readouterr()
    assert "CACHE MISS" in captured.err
    assert "CACHE HIT" in captured.err


def test_cached_call_different_options_are_separate():
    call_count = 0

    def api_fn():
        nonlocal call_count
        call_count += 1
        return MOCK_DATA

    cached_call("search", "q", {"n": 3}, api_fn)
    cached_call("search", "q", {"n": 5}, api_fn)
    assert call_count == 2
