"""RetryHandler — ADR-005 §2 Resilience Pattern. Enforces INV-009.

Fit criterion: Max 3 attempts, delays [2,4,8]s escalating.
    TransientError → retry. CatastrophicError → immediate fail.
    Escalate to fail-closed after max attempts.
"""

import logging
import time
from typing import Any, Callable, Optional

logger = logging.getLogger(__name__)

# Overridable for testing — do NOT patch time.sleep globally.
_sleep = time.sleep


class TransientError(Exception):
    """Base class for retryable errors.

    Fit criterion: only TransientError (and subclasses) trigger retry.
        Catastrophic errors must not be retried.
    """


class CatastrophicError(Exception):
    """Non-retryable error — immediate failure without retry.

    Fit criterion: Policy Core violations, authorization failures,
        and data corruption must fail fast — no retry attempted.
    """


class RetryableError(TransientError):
    """Generic retryable error within TransientError hierarchy.

    Fit criterion: retryable AI call failures (503, timeout, rate limit)
        inherit from this to trigger bounded retry.
    """


class MaxRetriesExceededError(Exception):
    """Raised when all retry attempts are exhausted.

    Fit criterion: after max_attempts, escalate to fail-closed. No silent
        fallthrough — caller must handle or propagate.
    """

    def __init__(
        self,
        attempts: int,
        last_error: Optional[Exception] = None,
    ) -> None:
        self.attempts = attempts
        self.last_error = last_error
        super().__init__(
            f"Max retries ({attempts}) exceeded. Last error: {last_error}"
        )


class RetryHandler:
    """Bounded retry with escalating delays for transient AI failures.

    Enforces INV-009: retry isolates transient failures, never retries
    catastrophic ones. Policy Core callers must NOT use retry on
    deterministic enforcement (CatastrophicError path).

    Usage:
        handler = RetryHandler()
        result = handler.call_with_retry(
            some_function,
            transient_errors=(RetryableError,),
        )
    """

    DEFAULT_MAX_ATTEMPTS: int = 3
    DEFAULT_DELAYS: list[int] = [2, 4, 8]

    # ── public API ────────────────────────────────────────────────────

    def call_with_retry(
        self,
        fn: Callable[..., Any],
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
        delays: Optional[list[int]] = None,
        transient_errors: Optional[tuple[type[Exception], ...]] = None,
    ) -> Any:
        """Call fn with bounded retry on transient errors.

        Fit criterion: max_attempts bounded. Delays escalate per
            delays list. Only transient_errors trigger retry —
            CatastrophicError raises immediately. After max_attempts,
            raises MaxRetriesExceededError.

        Args:
            fn: The callable to execute with retry.
            max_attempts: Maximum total attempts (including initial call).
            delays: Per-attempt delay in seconds. Defaults to [2, 4, 8].
                If more attempts than delay entries, reuse last delay.
            transient_errors: Tuple of exception types eligible for retry.
                Defaults to (TransientError,).

        Returns:
            The return value of fn on success.

        Raises:
            CatastrophicError: Immediately (not in transient_errors set).
            MaxRetriesExceededError: After exhausting max_attempts.
            Exception: Re-raised if not a known error type (safety: fail-closed).
        """
        if delays is None:
            delays = self.DEFAULT_DELAYS
        if transient_errors is None:
            transient_errors = (TransientError,)

        last_error: Optional[Exception] = None

        for attempt in range(max_attempts):
            try:
                return fn()
            except transient_errors as e:
                last_error = e
                logger.warning(
                    "Retry attempt %d/%d failed with %s: %s",
                    attempt + 1,
                    max_attempts,
                    type(e).__name__,
                    e,
                )
                # If this was the last attempt, don't sleep — fail.
                if attempt + 1 < max_attempts:
                    delay = self._calculate_delay(delays, attempt)
                    logger.info("Retry waiting %.1fs before next attempt", delay)
                    _sleep(delay)
            except CatastrophicError:
                logger.error("Catastrophic error — no retry. Failing immediately.")
                raise
            except Exception:
                # Unknown error types: fail-closed for safety.
                logger.exception("Unexpected error type — failing closed.")
                raise

        raise MaxRetriesExceededError(attempts=max_attempts, last_error=last_error)

    # ── internal helpers ──────────────────────────────────────────────

    @staticmethod
    def _calculate_delay(delays: list[int], attempt: int) -> int:
        """Return delay for given attempt index.

        Fit criterion: escalating delay — index into delays list,
            clamp to last value if attempt exceeds list length.

        Args:
            delays: Ordered list of per-attempt delays.
            attempt: Zero-based attempt index.

        Returns:
            Delay in seconds for this retry.
        """
        if attempt < len(delays):
            return delays[attempt]
        return delays[-1]
