"""Tests for exa_kit retry logic."""

from unittest import mock

import pytest

from exa_kit.client import _retry, _is_retryable, ExaKitError


def test_success_on_first_attempt():
    @_retry("test")
    def ok():
        return "success"

    assert ok() == "success"


@mock.patch("exa_kit.client.time.sleep")
def test_retry_on_connection_error(mock_sleep):
    attempts = 0

    @_retry("test")
    def flaky():
        nonlocal attempts
        attempts += 1
        if attempts < 2:
            raise ConnectionError("network down")
        return "recovered"

    assert flaky() == "recovered"
    assert attempts == 2
    mock_sleep.assert_called_once_with(1.0)


@mock.patch("exa_kit.client.time.sleep")
def test_retry_on_timeout_succeeds_attempt_3(mock_sleep):
    attempts = 0

    @_retry("test")
    def flaky():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise TimeoutError("timed out")
        return "ok"

    assert flaky() == "ok"
    assert attempts == 3
    assert mock_sleep.call_count == 2


@mock.patch("exa_kit.client.time.sleep")
def test_max_retries_exceeded_raises(mock_sleep):
    @_retry("test")
    def always_fail():
        raise ConnectionError("always down")

    with pytest.raises(ExaKitError, match="failed after 3 attempt"):
        always_fail()
    assert mock_sleep.call_count == 2


def test_non_retryable_error_raises_immediately():
    @_retry("test")
    def bad_auth():
        raise ValueError("invalid input")

    with pytest.raises(ExaKitError, match="failed after 1 attempt"):
        bad_auth()


def test_is_retryable_connection_error():
    assert _is_retryable(ConnectionError()) is True


def test_is_retryable_value_error():
    assert _is_retryable(ValueError()) is False
