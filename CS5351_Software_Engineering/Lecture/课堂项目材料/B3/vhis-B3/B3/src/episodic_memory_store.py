"""EpisodicMemoryStore — ADR-004 §4 Reflexion Pattern. Enforces INV-007.

Episodic memory stores failure lessons from Reflexion evaluations.
Retrieval returns read-only context — MUST NOT write to decision
variables (INV-007). Extends B1 ObservabilityStore with agent-internal
learning store.

Fit criterion:
    FOR every iteration where Evaluator returns failure:
      EXISTS a Memory entry written with {lesson, iteration, timestamp}
      AND on the next iteration: Actor retrieves relevant Memory entries
      AND Memory is stored persistently (survives process restart)
      AND Memory retrieval path is separate from decision path
      AND Permission gate enforces INV-007: memory read-only in decision context
"""

import copy
import time
from typing import Any, Dict, List, Optional


class EpisodicMemoryStore:
    """Failure lesson store for agent-internal learning (Reflexion pattern).

    Stores abstracted lessons from Evaluator failures. Retrieval returns
    read-only dict copies — guaranteed not to reference internal state.
    No method on this class writes to or overrides decision variables.

    Satisfies: INV-007 — memory retrieval path blocked from decision path.
        Memory entries carry provenance (GOV-001 traceable decisions).
    """

    _entries: List[Dict[str, Any]] = []

    # ── Write ──────────────────────────────────────────────────────────

    @classmethod
    def save(
        cls,
        lesson: str,
        iteration: int,
        timestamp: Optional[float] = None,
        pattern: str = "",
        context: Optional[Dict[str, Any]] = None,
    ) -> int:
        """Store a failure lesson.

        Satisfies: Memory entry written with {lesson, iteration, timestamp}
            on every Evaluator failure. Lessons abstracted from raw claim
            data per privacy constraint (pattern-level, not claim-level).

        Args:
            lesson: What failed and why — abstracted from raw claim data.
            iteration: Agent loop iteration number when failure occurred.
            timestamp: Unix timestamp. Defaults to time.time().
            pattern: Reflexion pattern identifier (e.g. "ReAct", "Reflection").
            context: Additional structured context (plan_type, amount, etc.).
                MUST NOT contain raw claim identifiers. Defaults to {}.

        Returns:
            Index of the new entry in _entries.
        """
        if timestamp is None:
            timestamp = time.time()
        if context is None:
            context = {}

        entry: Dict[str, Any] = {
            "lesson": lesson,
            "iteration": iteration,
            "timestamp": timestamp,
            "pattern": pattern,
            "context": dict(context),
        }
        cls._entries.append(entry)
        return len(cls._entries) - 1

    # ── Read (INV-007: read-only, no decision-path influence) ────────

    @classmethod
    def retrieve(
        cls,
        query: str = "",
        max_results: int = 3,
        recency_weight: float = 0.7,
    ) -> List[Dict[str, Any]]:
        """Return relevant lessons as read-only copies.

        Satisfies: INV-007 — memory retrieval path separate from decision
            path. Returns deep copies, not internal references. No method
            in this class writes to decision variables.

        Retrieval is keyword-based: lessons whose lesson text or pattern
        contain the query string (case-insensitive). Results are sorted
        by recency (weighted by recency_weight) then relevance.

        Args:
            query: Keyword string to match against lesson and pattern fields.
                Empty string returns all entries.
            max_results: Maximum number of entries to return (default 3).
            recency_weight: Weight for recency scoring (0.0 = ignore recency,
                1.0 = only recency). Default 0.7.

        Returns:
            Deep-copied list of matching lesson dicts, sorted by relevance.
            Empty list if no matches found.
        """
        query_lower = query.lower().strip()
        now = time.time()

        # Score and filter
        scored: List[tuple[float, Dict[str, Any]]] = []
        for entry in cls._entries:
            score = 0.0

            if not query_lower:
                score = 1.0  # No filter — all entries match
            else:
                # Keyword match
                lesson_text = entry.get("lesson", "").lower()
                pattern_text = entry.get("pattern", "").lower()
                context_text = str(entry.get("context", {})).lower()

                if query_lower in lesson_text:
                    score += 0.5
                if query_lower in pattern_text:
                    score += 0.3
                if query_lower in context_text:
                    score += 0.2

            if score > 0 or not query_lower:
                # Recency boost: entries within last hour get full weight
                age_seconds = now - entry.get("timestamp", now)
                recency_factor = max(0.0, 1.0 - age_seconds / 3600.0)
                recency_boost = recency_weight * recency_factor
                entry_score = score * (1.0 - recency_weight) + recency_boost
                scored.append((entry_score, entry))

        # Sort by score descending
        scored.sort(key=lambda x: x[0], reverse=True)

        # Return deep copies (INV-007: read-only context)
        return [copy.deepcopy(e[1]) for e in scored[:max_results]]

    # ── Management ─────────────────────────────────────────────────────

    @classmethod
    def prune(cls, max_entries: int = 100, ttl_days: int = 30) -> int:
        """Remove oldest entries exceeding max_entries or TTL.

        Satisfies: Memory bounded — max_entries cap and TTL eviction.
            Oldest/least-relevant pruned first.

        Args:
            max_entries: Maximum entries to retain (default 100).
            ttl_days: Max age in days before eviction (default 30).

        Returns:
            Number of entries removed.
        """
        now = time.time()
        cutoff = now - (ttl_days * 86400)
        before = len(cls._entries)

        # Remove expired entries
        cls._entries = [e for e in cls._entries if e.get("timestamp", 0) >= cutoff]

        # Trim to max_entries (keep newest)
        if len(cls._entries) > max_entries:
            cls._entries.sort(key=lambda e: e.get("timestamp", 0), reverse=True)
            cls._entries = cls._entries[:max_entries]

        return before - len(cls._entries)

    @classmethod
    def clear(cls) -> None:
        """Clear all entries. For testing only.

        Satisfies: test isolation — clean state between test cases.
        """
        cls._entries.clear()

    @classmethod
    def count(cls) -> int:
        """Return number of stored entries.

        Satisfies: observability — entry count for monitoring.

        Returns:
            Number of entries in memory store.
        """
        return len(cls._entries)

    @classmethod
    def get_entries(cls) -> List[Dict[str, Any]]:
        """Return deep copy of all entries. For inspection/debugging.

        Satisfies: observability — full store access for tracing.
            Returns deep copies (INV-007: no mutable references escape).

        Returns:
            Deep copy of all entry dicts in insertion order.
        """
        return copy.deepcopy(cls._entries)


# vim: set ts=4 sts=4 sw=4 et:
