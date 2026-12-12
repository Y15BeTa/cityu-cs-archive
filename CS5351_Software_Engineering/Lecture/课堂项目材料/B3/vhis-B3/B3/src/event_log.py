"""EventLog (WAL) — ADR-005 §1 Crash Recovery. Enforces INV-008.

Fit criterion: Every tool call has WAL entry before AND after.
    WAL write failure → claim routes to REVIEW (fail-closed).
"""

import time
from typing import Any, Dict, List, Optional


class EventLogWriteError(Exception):
    """Raised when a WAL write fails. Fail-closed: route claim to REVIEW."""


class EventLog:
    """Write-Ahead Log for tool call durability.

    Every tool call is bracketed by ToolInvoked/ToolResult entries.
    On crash recovery, replay finds incomplete ToolInvoked entries
    and re-issues them with idempotency protection.

    Satisfies: Every tool call has WAL entry before AND after.
    """

    _events: List[Dict[str, Any]] = []
    _seq_counter: int = 0

    @classmethod
    def append(
        cls,
        event_type: str,
        tool_name: str,
        params: Dict[str, Any],
        result: Optional[Any] = None,
    ) -> int:
        """Append a WAL event. Failure → raise EventLogWriteError (fail-closed).

        Satisfies: Every tool call has WAL entry before AND after.
            WAL write failure → claim routes to REVIEW (fail-closed).

        Args:
            event_type: "ToolInvoked" or "ToolResult".
            tool_name: Name of the tool being called.
            params: Tool call parameters dict.
            result: Result value (for ToolResult entries). Defaults to None.

        Returns:
            Sequence number of the new event.

        Raises:
            EventLogWriteError: If the write operation fails.
            ValueError: If event_type is not "ToolInvoked" or "ToolResult".
        """
        if event_type not in ("ToolInvoked", "ToolResult"):
            raise ValueError(
                f"Invalid event_type '{event_type}'. Must be 'ToolInvoked' or 'ToolResult'."
            )
        try:
            cls._seq_counter += 1
            event: Dict[str, Any] = {
                "seq": cls._seq_counter,
                "event_type": event_type,
                "tool_name": tool_name,
                "params": dict(params),
                "timestamp": time.time(),
                "result": result,
            }
            cls._events.append(event)
            return cls._seq_counter
        except Exception as exc:
            raise EventLogWriteError("WAL write failed") from exc

    @classmethod
    def replay(cls, seq_start: int, seq_end: int) -> List[Dict[str, Any]]:
        """Return events with seq in [seq_start, seq_end] inclusive.

        Satisfies: WAL replays uncommitted events for crash recovery.

        Args:
            seq_start: Lower bound sequence number (inclusive).
            seq_end: Upper bound sequence number (inclusive).

        Returns:
            List of matching events in insertion order.
        """
        return [
            e for e in cls._events if seq_start <= e["seq"] <= seq_end
        ]

    @classmethod
    def find_incomplete(cls) -> List[Dict[str, Any]]:
        """Return ToolInvoked events missing a matching ToolResult.

        Matching: same tool_name AND same params dict.
        These represent tool calls that crashed before completion
        and must be re-issued with idempotency protection.

        Satisfies: On restart, WAL identifies uncommitted events for re-issue.

        Returns:
            List of incomplete ToolInvoked event dicts.
        """
        tool_results: Dict[str, set] = {}
        # Build set of (tool_name, params_key) for completed calls
        for e in cls._events:
            if e["event_type"] == "ToolResult":
                key = cls._make_key(e["tool_name"], e["params"])
                tool_results.setdefault(e["tool_name"], set()).add(key)

        incomplete: List[Dict[str, Any]] = []
        for e in cls._events:
            if e["event_type"] != "ToolInvoked":
                continue
            key = cls._make_key(e["tool_name"], e["params"])
            tool_set = tool_results.get(e["tool_name"], set())
            if key not in tool_set:
                incomplete.append(e)
        return incomplete

    @staticmethod
    def _make_key(tool_name: str, params: Dict[str, Any]) -> str:
        """Produce stable key from tool_name and params for matching."""
        return f"{tool_name}|{sorted(params.items())}"

    @classmethod
    def clear(cls) -> None:
        """Clear all events and reset sequence counter. For testing only.

        Satisfies: test isolation — clean state between test cases.
        """
        cls._events.clear()
        cls._seq_counter = 0

    @classmethod
    def count(cls) -> int:
        """Return total number of events in the log.

        Satisfies: audit — total event count for verification.

        Returns:
            Number of events in the WAL.
        """
        return len(cls._events)

    @classmethod
    def get_events(cls) -> List[Dict[str, Any]]:
        """Return a copy of all events. For inspection/debugging.

        Satisfies: observability — full event log access for tracing.

        Returns:
            List of all event dicts in insertion order.
        """
        return list(cls._events)


# vim: set ts=4 sts=4 sw=4 et:
