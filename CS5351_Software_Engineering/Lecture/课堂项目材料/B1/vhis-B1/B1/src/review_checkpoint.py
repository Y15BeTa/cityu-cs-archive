"""
VHIS Review Checkpoint Store — Per-Workflow State Management.

Architecture: Candidate B — Guarded Hybrid.
Source: docs/architecture/memory-design.md (SA S57 worked example).
REQs enforced: FR-002 (over-limit → checkpoint), FR-004 (dual-reviewer, future).

Responsibility: Owns per-claim workflow state that survives reviewer session
boundaries. Distinct from ObservabilityStore which owns durable cross-claim
evidence for audit compliance.
"""

import json
import hashlib
import time
from typing import Any, Dict, Optional


class ReviewCheckpointStore:
    """Per-workflow checkpoint state for VHIS claim review.

    Checkpoint is ephemeral — exists only while a claim is in REVIEW status.
    Deleted after final decision + 90 days.

    Design (from SA S57):
        - State contents: claim_id, plan_type, amount, raw_ai_output,
          review_status, escalation_deadline
        - Write policy: written on over-limit detection + reviewer action
        - Retrieval policy: loaded by thread_id on resume
        - Ownership: ReviewCheckpointStore owns checkpoint I/O
        - Retention: final decision + 90 days
        - Privacy: patient-identifiable data hashed in checkpoint
    """

    # In-memory store for demonstration. Production: persistent storage.
    _checkpoints: Dict[str, Dict[str, Any]] = {}
    _escalation_deadline_seconds = 48 * 3600  # 48 hours default SLA

    @classmethod
    def save(cls, thread_id: str, state: Dict[str, Any]) -> None:
        """Write a checkpoint for a paused review.

        Args:
            thread_id: Unique review session identifier (e.g., 'review-1234').
            state: Claim state dict with keys:
                claim_id, plan_type, amount, raw_ai_output,
                review_status, escalation_deadline.
        """
        # Hash patient-identifiable data for privacy (SA S57)
        safe_state = dict(state)
        if "patient_id" in safe_state:
            safe_state["patient_id_hash"] = hashlib.sha256(
                str(safe_state.pop("patient_id")).encode()
            ).hexdigest()[:16]

        # Set escalation deadline if not provided
        if "escalation_deadline" not in safe_state:
            safe_state["escalation_deadline"] = (
                time.time() + cls._escalation_deadline_seconds
            )

        safe_state["checkpointed_at"] = time.time()
        cls._checkpoints[thread_id] = safe_state

    @classmethod
    def load(cls, thread_id: str) -> Optional[Dict[str, Any]]:
        """Load a checkpoint by review thread ID.

        Args:
            thread_id: The review session to resume.

        Returns:
            Checkpoint state dict, or None if no checkpoint exists.
        """
        return cls._checkpoints.get(thread_id)

    @classmethod
    def update(cls, thread_id: str, updates: Dict[str, Any]) -> None:
        """Update fields in an existing checkpoint.

        Args:
            thread_id: The review session to update.
            updates: Key-value pairs to merge into checkpoint state.

        Raises:
            KeyError: If no checkpoint exists for thread_id.
        """
        if thread_id not in cls._checkpoints:
            raise KeyError(f"No checkpoint found for thread: {thread_id}")
        cls._checkpoints[thread_id].update(updates)

    @classmethod
    def finalize(cls, thread_id: str) -> Optional[Dict[str, Any]]:
        """Mark a checkpoint as resolved and return it for archival.

        The checkpoint is retained for 90 days per retention policy,
        then pruned. After finalization, the review is complete.

        Args:
            thread_id: The review session to finalize.

        Returns:
            Final checkpoint state, or None if no checkpoint exists.
        """
        checkpoint = cls._checkpoints.pop(thread_id, None)
        if checkpoint:
            checkpoint["finalized_at"] = time.time()
            checkpoint["retain_until"] = time.time() + (90 * 24 * 3600)
        return checkpoint

    @classmethod
    def is_expired(cls, thread_id: str) -> bool:
        """Check if a review has exceeded its escalation deadline.

        Args:
            thread_id: The review session to check.

        Returns:
            True if the escalation deadline has passed.
        """
        checkpoint = cls._checkpoints.get(thread_id)
        if not checkpoint:
            return False
        return time.time() > checkpoint.get("escalation_deadline", float("inf"))

    @classmethod
    def clear(cls) -> None:
        """Clear all checkpoints (for testing)."""
        cls._checkpoints.clear()

    @classmethod
    def active_count(cls) -> int:
        """Return the number of active (in-review) checkpoints."""
        return len(cls._checkpoints)

    @classmethod
    def expired_count(cls) -> int:
        """Return the number of reviews that have exceeded their SLA."""
        return sum(1 for tid in cls._checkpoints if cls.is_expired(tid))


# ---------------------------------------------------------------------------
# CHANGELOG
# ---------------------------------------------------------------------------
# [2026-07-07] Created from docs/architecture/memory-design.md (SA S57).
#   - Implements per-workflow checkpoint state.
#   - Patient data hashing for privacy.
#   - Escalation deadline tracking (AVAIL-001, future capstone).
#   - 90-day retention after finalization.
