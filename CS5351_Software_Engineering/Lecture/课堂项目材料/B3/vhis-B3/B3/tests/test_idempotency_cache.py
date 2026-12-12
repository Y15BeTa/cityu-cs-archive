"""Test IdempotencyCache — ADR-005 §1 Crash Recovery. Enforces INV-008.

Fit criterion: Same key+input → cached result.
    Key collision → REVIEW (fail-closed).
"""

import pytest
from idempotency_cache import IdempotencyCache, IdempotencyCollisionError


@pytest.fixture(autouse=True)
def _clear_cache():
    """Ensure clean cache state before each test."""
    IdempotencyCache.clear()
    yield
    IdempotencyCache.clear()


@pytest.mark.offline
def test_cache_lookup_miss():
    """ADR-005 §1: lookup returns None for unknown key."""
    result = IdempotencyCache.lookup("nonexistent_key")
    assert result is None


@pytest.mark.offline
def test_cache_then_lookup_hit():
    """ADR-005 §1: cache then lookup returns same result."""
    IdempotencyCache.cache("VHIS-100|enforce_limits", {"approved": True})
    result = IdempotencyCache.lookup("VHIS-100|enforce_limits")
    assert result == {"approved": True}


@pytest.mark.offline
def test_cache_same_key_same_result_returns_false():
    """ADR-005 §1: same key+result → returns False (duplicate detected)."""
    first = IdempotencyCache.cache("VHIS-200|calculate", {"amount": 12000})
    assert first is True
    second = IdempotencyCache.cache("VHIS-200|calculate", {"amount": 12000})
    assert second is False  # duplicate, no-op


@pytest.mark.offline
def test_cache_key_collision_different_result_raises():
    """ADR-005 §1: key collision with different result → IdempotencyCollisionError."""
    IdempotencyCache.cache("VHIS-300|enforce_limits", {"approved": True})
    with pytest.raises(IdempotencyCollisionError) as exc_info:
        IdempotencyCache.cache("VHIS-300|enforce_limits", {"approved": False})
    assert "Key collision" in str(exc_info.value)


@pytest.mark.offline
def test_cache_lookup_integration():
    """ADR-005 §1: full round-trip lookup→cache→lookup."""
    key = "VHIS-400|enforce_limits"
    # Initial: miss
    assert IdempotencyCache.lookup(key) is None
    # Cache
    IdempotencyCache.cache(key, {"action": "APPROVE", "amount": 15000})
    # Now hit
    result = IdempotencyCache.lookup(key)
    assert result == {"action": "APPROVE", "amount": 15000}
