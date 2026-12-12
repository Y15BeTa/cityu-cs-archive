"""Test LeaseManager — ADR-005 §1 Crash Recovery. Enforces INV-008.

Fit criterion: Task acquires TTL lease before execution.
    Two workers: only one holds valid lease.
    Lease expiry → abort + reconcile.
"""

import time

import pytest
from lease_manager import LeaseManager


@pytest.fixture(autouse=True)
def _clear_leases():
    """Ensure clean lease state before each test."""
    LeaseManager.clear()
    yield
    LeaseManager.clear()


@pytest.mark.offline
def test_lease_acquire_success():
    """ADR-005 §1: acquire returns True for new task."""
    result = LeaseManager.acquire("task-1", "worker-A")
    assert result is True


@pytest.mark.offline
def test_lease_acquire_rejects_second_worker():
    """ADR-005 §1: second worker cannot acquire same task."""
    LeaseManager.acquire("task-2", "worker-A")
    result = LeaseManager.acquire("task-2", "worker-B")
    assert result is False


@pytest.mark.offline
def test_lease_release_by_holder():
    """ADR-005 §1: holder can release lease."""
    LeaseManager.acquire("task-3", "worker-A")
    result = LeaseManager.release("task-3", "worker-A")
    assert result is True
    # After release, lease no longer valid
    assert not LeaseManager.is_valid("task-3", "worker-A")


@pytest.mark.offline
def test_lease_release_by_wrong_worker_returns_false():
    """ADR-005 §1: non-holder cannot release."""
    LeaseManager.acquire("task-4", "worker-A")
    result = LeaseManager.release("task-4", "worker-B")
    assert result is False
    # Original holder still valid
    assert LeaseManager.is_valid("task-4", "worker-A")


@pytest.mark.offline
def test_lease_expiry_allows_new_worker():
    """ADR-005 §1: expired lease allows new worker to claim."""
    # Acquire with very short TTL
    LeaseManager.acquire("task-5", "worker-A", ttl_seconds=0)
    # Wait for expiry
    time.sleep(0.01)
    # New worker can claim
    result = LeaseManager.acquire("task-5", "worker-B", ttl_seconds=30)
    assert result is True


@pytest.mark.offline
def test_lease_is_valid():
    """ADR-005 §1: is_valid returns True for valid lease, False after release."""
    LeaseManager.acquire("task-6", "worker-A")
    assert LeaseManager.is_valid("task-6", "worker-A")
    LeaseManager.release("task-6", "worker-A")
    assert not LeaseManager.is_valid("task-6", "worker-A")


@pytest.mark.offline
def test_lease_extend():
    """ADR-005 §1: extend prolongs lease TTL."""
    LeaseManager.acquire("task-7", "worker-A", ttl_seconds=5)
    assert LeaseManager.is_valid("task-7", "worker-A")
    result = LeaseManager.extend("task-7", "worker-A", ttl_seconds=300)
    assert result is True
    assert LeaseManager.is_valid("task-7", "worker-A")
