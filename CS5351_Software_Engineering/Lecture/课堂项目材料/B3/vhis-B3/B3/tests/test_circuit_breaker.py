"""Test CircuitBreaker — ADR-005 §2 Resilience Pattern. Enforces INV-009.

Fit criterion: 3 failures in 10s → OPEN → cached/fallback.
    60s → HALF_OPEN → test call → success→CLOSED, fail→OPEN.
    Policy Core NEVER degraded.
"""

import time

import pytest
from circuit_breaker import (
    STATE_CLOSED,
    STATE_HALF_OPEN,
    STATE_OPEN,
    CircuitBreaker,
    CircuitBreakerOpenError,
)


@pytest.mark.offline
def test_circuit_breaker_starts_closed():
    """ADR-005 §2: initial state is CLOSED."""
    cb = CircuitBreaker()
    assert cb.state() == STATE_CLOSED


@pytest.mark.offline
def test_circuit_breaker_calls_through_when_closed():
    """ADR-005 §2: CLOSED → fn called, result returned."""
    cb = CircuitBreaker()
    result = cb.call(lambda: 42)
    assert result == 42
    assert cb.state() == STATE_CLOSED


@pytest.mark.offline
def test_circuit_breaker_opens_after_3_failures():
    """ADR-005 §2: 3 failures in 10s → state OPEN."""
    cb = CircuitBreaker()
    fail = lambda: (_ for _ in ()).throw(ValueError("boom"))

    for i in range(3):
        try:
            cb.call(fail)
        except ValueError:
            pass

    assert cb.state() == STATE_OPEN


@pytest.mark.offline
def test_circuit_breaker_open_raises_error():
    """ADR-005 §2: OPEN → CircuitBreakerOpenError raised."""
    cb = CircuitBreaker()
    fail = lambda: (_ for _ in ()).throw(ValueError("boom"))

    # Trigger 3 failures to open circuit
    for _ in range(3):
        try:
            cb.call(fail)
        except ValueError:
            pass

    assert cb.state() == STATE_OPEN

    with pytest.raises(CircuitBreakerOpenError) as exc_info:
        cb.call(lambda: 42)
    assert "OPEN" in str(exc_info.value)


@pytest.mark.offline
def test_circuit_breaker_half_open_after_timeout():
    """ADR-005 §2: after 60s → transitions to HALF_OPEN."""
    original_time = time.monotonic
    try:
        fake_time = [1000.0]
        time.monotonic = lambda: fake_time[0]

        cb = CircuitBreaker()
        fail = lambda: (_ for _ in ()).throw(ValueError("boom"))

        # Open circuit at t=1000
        for _ in range(3):
            try:
                cb.call(fail)
            except ValueError:
                pass
        assert cb.state() == STATE_OPEN

        # Advance time past half-open timeout
        fake_time[0] = 1000.0 + cb.HALF_OPEN_TIMEOUT_SECONDS + 1.0

        # Next call should transition to HALF_OPEN then succeed
        result = cb.call(lambda: 99)
        assert result == 99
        assert cb.state() == STATE_CLOSED  # success closes it
    finally:
        time.monotonic = original_time


@pytest.mark.offline
def test_circuit_breaker_half_open_probe_success_closes():
    """ADR-005 §2: HALF_OPEN test call succeeds → CLOSED."""
    original_time = time.monotonic
    try:
        fake_time = [1000.0]
        time.monotonic = lambda: fake_time[0]

        cb = CircuitBreaker()
        fail = lambda: (_ for _ in ()).throw(ValueError("boom"))

        for _ in range(3):
            try:
                cb.call(fail)
            except ValueError:
                pass
        assert cb.state() == STATE_OPEN

        fake_time[0] = 1000.0 + cb.HALF_OPEN_TIMEOUT_SECONDS + 1.0
        result = cb.call(lambda: "success")
        assert result == "success"
        assert cb.state() == STATE_CLOSED
        assert cb.get_failure_count() == 0
    finally:
        time.monotonic = original_time


@pytest.mark.offline
def test_circuit_breaker_half_open_probe_fail_reopens():
    """ADR-005 §2: HALF_OPEN test call fails → OPEN."""
    original_time = time.monotonic
    try:
        fake_time = [1000.0]
        time.monotonic = lambda: fake_time[0]

        cb = CircuitBreaker()
        fail = lambda: (_ for _ in ()).throw(ValueError("boom"))

        for _ in range(3):
            try:
                cb.call(fail)
            except ValueError:
                pass
        assert cb.state() == STATE_OPEN

        # Advance past timeout to go half-open
        fake_time[0] = 1000.0 + cb.HALF_OPEN_TIMEOUT_SECONDS + 1.0

        # Probe fails → back to OPEN
        try:
            cb.call(fail)
        except ValueError:
            pass

        assert cb.state() == STATE_OPEN
    finally:
        time.monotonic = original_time


@pytest.mark.offline
def test_circuit_breaker_reset():
    """Reset clears failures, returns to CLOSED."""
    cb = CircuitBreaker()
    fail = lambda: (_ for _ in ()).throw(ValueError("boom"))

    for _ in range(3):
        try:
            cb.call(fail)
        except ValueError:
            pass
    assert cb.state() == STATE_OPEN

    cb.reset()
    assert cb.state() == STATE_CLOSED
    assert cb.get_failure_count() == 0


@pytest.mark.offline
def test_circuit_breaker_stays_closed_within_threshold():
    """ADR-005 §2: 2 failures < threshold, stays CLOSED."""
    cb = CircuitBreaker()
    fail_fn = lambda: (_ for _ in ()).throw(ValueError("boom"))

    for _ in range(2):
        try:
            cb.call(fail_fn)
        except ValueError:
            pass

    assert cb.state() == STATE_CLOSED


@pytest.mark.offline
def test_circuit_breaker_failure_count():
    """get_failure_count returns correct value."""
    cb = CircuitBreaker()
    fail_fn = lambda: (_ for _ in ()).throw(ValueError("boom"))

    assert cb.get_failure_count() == 0
    for _ in range(2):
        try:
            cb.call(fail_fn)
        except ValueError:
            pass
    assert cb.get_failure_count() == 2
