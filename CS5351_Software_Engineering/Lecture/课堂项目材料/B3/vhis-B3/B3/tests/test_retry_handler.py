"""Test RetryHandler — ADR-005 §2 Resilience Pattern. Enforces INV-009.

Fit criterion: Max 3 attempts, delays [2,4,8]s escalating.
    TransientError → retry. CatastrophicError → immediate fail.
    Escalate to fail-closed after max attempts.
"""

import pytest
from retry_handler import (
    RetryHandler,
    TransientError,
    CatastrophicError,
    MaxRetriesExceededError,
    RetryableError,
)


@pytest.fixture(autouse=True)
def _mock_sleep(monkeypatch):
    """Mock sleep to avoid actual delays in tests."""
    import retry_handler
    monkeypatch.setattr(retry_handler, "_sleep", lambda x: None)


@pytest.mark.offline
def test_retry_success_on_first_attempt():
    """ADR-005 §2: fn succeeds → return result, 1 attempt."""
    handler = RetryHandler()
    call_count = [0]

    def succeed():
        call_count[0] += 1
        return 42

    result = handler.call_with_retry(succeed)
    assert result == 42
    assert call_count[0] == 1  # only one call needed


@pytest.mark.offline
def test_retry_transient_error_retries():
    """ADR-005 §2: TransientError → retry up to max."""
    handler = RetryHandler()
    call_count = [0]

    def flaky():
        call_count[0] += 1
        if call_count[0] < 3:
            raise TransientError("flaky service")
        return "success"

    result = handler.call_with_retry(flaky, max_attempts=3)
    assert result == "success"
    assert call_count[0] == 3


@pytest.mark.offline
def test_retry_catastrophic_error_immediate():
    """ADR-005 §2: CatastrophicError → raise immediately, no retry."""
    handler = RetryHandler()
    call_count = [0]

    def doomed():
        call_count[0] += 1
        raise CatastrophicError("fatal")

    with pytest.raises(CatastrophicError):
        handler.call_with_retry(doomed, max_attempts=3)

    assert call_count[0] == 1  # only called once, no retry


@pytest.mark.offline
def test_retry_max_attempts_exceeded():
    """ADR-005 §2: after max retries → MaxRetriesExceededError."""
    handler = RetryHandler()

    def always_fails():
        raise TransientError("still failing")

    with pytest.raises(MaxRetriesExceededError) as exc_info:
        handler.call_with_retry(always_fails, max_attempts=3)

    assert "Max retries" in str(exc_info.value)
    assert exc_info.value.attempts == 3


@pytest.mark.offline
def test_retry_delays_sequence():
    """ADR-005 §2: delays follow [2,4,8] sequence."""
    handler = RetryHandler()
    # Test that delays are accessed correctly
    delays = [2, 4, 8]
    for i, expected in enumerate(delays):
        actual = handler._calculate_delay(delays, i)
        assert actual == expected

    # Beyond list length, uses last value
    assert handler._calculate_delay(delays, 5) == 8


@pytest.mark.offline
def test_retry_success_on_retry():
    """ADR-005 §2: fn fails twice, succeeds on 3rd attempt."""
    handler = RetryHandler()
    call_count = [0]

    def flaky_twice():
        call_count[0] += 1
        if call_count[0] < 3:
            raise RetryableError("attempt {0}".format(call_count[0]))
        return "finally"

    result = handler.call_with_retry(flaky_twice, max_attempts=3)
    assert result == "finally"
    assert call_count[0] == 3
