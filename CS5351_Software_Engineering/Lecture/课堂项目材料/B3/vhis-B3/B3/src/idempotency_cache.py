"""IdempotencyCache — ADR-005 §1 Crash Recovery. Enforces INV-008.

Fit criterion: Same key+input → cached result.
    Key collision → REVIEW (fail-closed).
    Wraps Policy Core (B1 #5) and CheckpointStore (B1 #9).
"""

from typing import Any, Dict, Optional


class IdempotencyCollisionError(Exception):
    """Raised when key exists and cached result differs from new result.

    Fail-closed: route claim to REVIEW.
    """


class IdempotencyCache:
    """Prevent duplicate execution of state-mutating operations.

    Every state-mutating operation declares an idempotency key
    (format: ``{claim_id}|{operation}``). On retry, the cached
    result is returned instead of re-executing.

    Satisfies: Same key+input → cached result.
    """

    _cache: Dict[str, Any] = {}

    @classmethod
    def lookup(cls, key: str) -> Optional[Any]:
        """Return cached result for key, or None if not cached.

        Satisfies: idempotency — safe to replay without side effects.

        Key format: ``{claim_id}|{operation}``
            Example: ``"VHIS-1234|enforce_limits"``

        Args:
            key: Idempotency key string.

        Returns:
            Cached result value, or None if key not found.
        """
        return cls._cache.get(key)

    @classmethod
    def cache(cls, key: str, result: Any) -> bool:
        """Store result under key. Detect idempotency collisions.

        Satisfies: Same key+input → cached result.
            Key collision → REVIEW (fail-closed).

        Behavior:
            - Key not present → store, return True (new entry).
            - Key present, result matches → return False (duplicate, no-op).
            - Key present, result differs → raise IdempotencyCollisionError
              (fail-closed: route to REVIEW).

        Args:
            key: Idempotency key string.
            result: Result to cache.

        Returns:
            True if new entry was created, False if duplicate (same result).

        Raises:
            IdempotencyCollisionError: If key exists with different result.
        """
        if key in cls._cache:
            existing = cls._cache[key]
            if existing == result:
                return False  # duplicate — same outcome, no action needed
            raise IdempotencyCollisionError(
                f"Key collision: '{key}' has cached={existing!r}, new={result!r}"
            )
        cls._cache[key] = result
        return True

    @classmethod
    def clear(cls) -> None:
        """Clear all cached entries. For testing only.

        Satisfies: test isolation — clean state between test cases.
        """
        cls._cache.clear()


# vim: set ts=4 sts=4 sw=4 et:
