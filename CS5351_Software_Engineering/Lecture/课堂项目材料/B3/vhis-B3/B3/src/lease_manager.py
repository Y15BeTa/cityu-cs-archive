"""LeaseManager — ADR-005 §1 Crash Recovery. Enforces INV-008.

Fit criterion: Task acquires TTL lease before execution.
    Two workers: only one holds valid lease.
    Lease expiry → abort + reconcile.
"""

import time
from typing import Dict


class LeaseManager:
    """TTL-based task lease manager for crash-safe execution.

    Each task must acquire a lease before processing. Only the lease
    holder may execute the task. If a worker crashes, the lease expires
    and another worker can claim the task.

    Satisfies: Two workers — only one holds valid lease.
    """

    _leases: Dict[str, Dict] = {}

    @classmethod
    def acquire(
        cls, task_id: str, worker_id: str, ttl_seconds: int = 30
    ) -> bool:
        """Attempt to acquire lease for a task.

        Satisfies: Task acquires TTL lease before execution.
            Two workers: only one holds valid lease.
            Lease expiry → abort + reconcile.

        Rules:
            - No existing lease → acquire, return True.
            - Existing lease by SAME worker → renew, return True.
            - Existing lease by OTHER worker, NOT expired → return False.
            - Existing lease by OTHER worker, EXPIRED → claim, return True.

        Args:
            task_id: Unique task identifier.
            worker_id: Worker attempting to acquire the lease.
            ttl_seconds: Lease time-to-live in seconds (default 30).

        Returns:
            True if lease acquired or renewed, False if another worker
            holds a valid lease.
        """
        now = time.time()
        existing = cls._leases.get(task_id)

        if existing is None:
            cls._leases[task_id] = {
                "worker_id": worker_id,
                "expires_at": now + ttl_seconds,
            }
            return True

        if existing["worker_id"] == worker_id:
            # Same worker: renew the lease
            existing["expires_at"] = now + ttl_seconds
            return True

        if now >= existing["expires_at"]:
            # Expired — new worker can claim
            cls._leases[task_id] = {
                "worker_id": worker_id,
                "expires_at": now + ttl_seconds,
            }
            return True

        # Another worker holds a valid lease
        return False

    @classmethod
    def is_valid(cls, task_id: str, worker_id: str) -> bool:
        """Check whether a lease exists, worker matches, and not expired.

        Satisfies: Lease validity checked before each action.

        Args:
            task_id: Task identifier.
            worker_id: Worker claiming the lease.

        Returns:
            True if the lease is valid for this worker.
        """
        existing = cls._leases.get(task_id)
        if existing is None:
            return False
        if existing["worker_id"] != worker_id:
            return False
        if time.time() >= existing["expires_at"]:
            return False
        return True

    @classmethod
    def release(cls, task_id: str, worker_id: str) -> bool:
        """Release a lease. Only the lease holder may release.

        Satisfies: Lease expiry → abort + reconcile.

        Args:
            task_id: Task identifier.
            worker_id: Worker requesting release.

        Returns:
            True if the lease was released, False if not the holder
            or no lease exists.
        """
        existing = cls._leases.get(task_id)
        if existing is None:
            return False
        if existing["worker_id"] != worker_id:
            return False
        del cls._leases[task_id]
        return True

    @classmethod
    def extend(cls, task_id: str, worker_id: str, ttl_seconds: int = 30) -> bool:
        """Extend a valid lease. Only the lease holder may extend.

        Satisfies: Long-running task can extend lease to avoid expiry.

        Args:
            task_id: Task identifier.
            worker_id: Worker requesting extension.
            ttl_seconds: Additional TTL seconds from now (default 30).

        Returns:
            True if the lease was extended, False if not holder or
            no lease or lease expired.
        """
        if not cls.is_valid(task_id, worker_id):
            return False
        cls._leases[task_id]["expires_at"] = time.time() + ttl_seconds
        return True

    @classmethod
    def clear(cls) -> None:
        """Clear all leases. For testing only.

        Satisfies: test isolation — clean state between test cases.
        """
        cls._leases.clear()


# vim: set ts=4 sts=4 sw=4 et:
