"""Tests for exa_kit.config."""

import os
from unittest import mock

import pytest


def test_get_api_key_from_env():
    with mock.patch.dict(os.environ, {"EXA_API_KEY": "test-key-123"}):
        from exa_kit.config import get_api_key
        assert get_api_key() == "test-key-123"


def test_get_api_key_missing_raises():
    with mock.patch.dict(os.environ, {}, clear=True):
        from exa_kit import config
        config._overrides.clear()
        orig = os.environ.pop("EXA_API_KEY", None)
        try:
            with pytest.raises(RuntimeError, match="EXA_API_KEY is not set"):
                config.get_api_key()
        finally:
            if orig is not None:
                os.environ["EXA_API_KEY"] = orig


def test_configure_overrides_key():
    from exa_kit.config import configure, get_api_key, _overrides
    _overrides.clear()
    configure(api_key="override-key")
    assert get_api_key() == "override-key"
    _overrides.clear()


def test_get_defaults_returns_dict():
    from exa_kit.config import get_defaults
    d = get_defaults()
    assert d["num_results"] == 3
    assert d["max_num_results"] == 10
    assert d["highlights_chars"] == 200
    assert d["budget_warn_threshold"] == 0.50
