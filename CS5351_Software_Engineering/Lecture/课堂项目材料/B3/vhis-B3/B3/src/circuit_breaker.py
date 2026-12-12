"""CircuitBreaker — ADR-005 §2 Resilience Pattern. Enforces INV-009.

Fit criterion: 3 failures in 10s → OPEN → cached/fallback.
    60s → HALF_OPEN → test call → success→CLOSED, fail→OPEN.
    Policy Core NEVER degraded — circuit breaker only wraps AI calls.
"""

import logging
import time
from typing import Any, Callable, Optional

logger = logging.getLogger(__name__)

STATE_CLOSED = "CLOSED"
STATE_OPEN = "OPEN"
STATE_HALF_OPEN = "HALF_OPEN"


class CircuitBreakerOpenError(Exception):
    """Raised when a call is attempted while the circuit breaker is OPEN.

    Fit criterion: OPEN state prevents calls — caller must use cached/fallback.
    """

    def __init__(self, message: str = "Circuit breaker OPEN") -> None:
        super().__init__(message)


class CircuitBreaker:
    """Three-state circuit breaker isolating failing AI calls.

    States: CLOSED → OPEN → HALF_OPEN → CLOSED (on success).
    Prevents cascade failures per INV-009. Never wraps Policy Core
    (deterministic enforcement must not be degraded).
    """

    FAILURE_THRESHOLD: int = 3
    FAILURE_WINDOW_SECONDS: float = 10.0
    HALF_OPEN_TIMEOUT_SECONDS: float = 60.0

    def __init__(self) -> None:
        self._state: str = STATE_CLOSED
        self._failure_timestamps: list[float] = []
        self._open_since: Optional[float] = None

    # ── public API ────────────────────────────────────────────────────

    def call(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
        """Invoke fn through the circuit breaker state machine.

        Fit criterion: CLOSED → call fn, record failures, check threshold.
            OPEN → raise CircuitBreakerOpenError. HALF_OPEN → allow 1 probe
            call; success transitions to CLOSED, failure back to OPEN.

        Args:
            fn: The callable to protect.
            *args: Positional arguments for fn.
            **kwargs: Keyword arguments for fn.

        Returns:
            The return value of fn on success.

        Raises:
            CircuitBreakerOpenError: If circuit is OPEN.
            Exception: Re-raises fn's exception after recording failure.
        """
        # Pre-transition checks
        if self._state == STATE_OPEN:
            if self._should_half_open():
                self._transition(STATE_HALF_OPEN)
            else:
                raise CircuitBreakerOpenError()

        try:
            result = fn(*args, **kwargs)
        except Exception:
            self._record_failure()
            if self._state == STATE_HALF_OPEN:
                # Probe failed — back to OPEN
                self._open_since = time.monotonic()
                self._transition(STATE_OPEN)
            elif self._state == STATE_CLOSED and self.get_failure_count() >= self.FAILURE_THRESHOLD:
                self._open_since = time.monotonic()
                self._transition(STATE_OPEN)
            raise  # re-raise for caller
        else:
            # Success
            if self._state == STATE_HALF_OPEN:
                self.reset()  # back to CLOSED, clear failures
            return result

    def state(self) -> str:
        """Return current circuit breaker state.

        Fit criterion: observable state for monitoring and testing.
        """
        return self._state

    def reset(self) -> None:
        """Reset circuit breaker to CLOSED and clear failure history.

        Fit criterion: successful HALF_OPEN probe → full recovery (CLOSED).
        """
        self._state = STATE_CLOSED
        self._failure_timestamps.clear()
        self._open_since = None

    def get_failure_count(self) -> int:
        """Return number of failures within the rolling window.

        Fit criterion: transparent failure tracking for observability.
        """
        self._prune_failures()
        return len(self._failure_timestamps)

    # ── internal helpers ──────────────────────────────────────────────

    def _record_failure(self) -> None:
        """Add current timestamp and prune failures outside window.

        Fit criterion: rolling-window failure counting enforces INV-009
            threshold within FAILURE_WINDOW_SECONDS.
        """
        self._failure_timestamps.append(time.monotonic())
        self._prune_failures()

    def _prune_failures(self) -> None:
        """Remove failure timestamps older than FAILURE_WINDOW_SECONDS.

        Fit criterion: stale failures must not keep circuit open indefinitely.
        """
        cutoff = time.monotonic() - self.FAILURE_WINDOW_SECONDS
        self._failure_timestamps = [
            ts for ts in self._failure_timestamps if ts >= cutoff
        ]

    def _should_half_open(self) -> bool:
        """Check whether HALF_OPEN timeout has elapsed since OPEN.

        Fit criterion: after HALF_OPEN_TIMEOUT_SECONDS, allow probe call
            to test if the underlying service has recovered.

        Returns:
            True if enough time has passed since the circuit opened.
        """
        if self._open_since is None:
            return False
        elapsed = time.monotonic() - self._open_since
        return elapsed >= self.HALF_OPEN_TIMEOUT_SECONDS

    def _transition(self, new_state: str) -> None:
        """Log state change and update internal state.

        Fit criterion: every state transition is observable via logging.
        """
        old_state = self._state
        self._state = new_state
        logger.info(
            "CircuitBreaker transition: %s → %s (failures=%d)",
            old_state,
            new_state,
            self.get_failure_count(),
        )
