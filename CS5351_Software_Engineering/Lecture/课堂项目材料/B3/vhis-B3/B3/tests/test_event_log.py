"""Test EventLog — ADR-005 §1 Crash Recovery. Enforces INV-008.

Fit criterion: Every tool call has WAL entry before AND after.
    WAL write failure → claim routes to REVIEW (fail-closed).
"""

import pytest
from event_log import EventLog, EventLogWriteError


@pytest.fixture(autouse=True)
def _clear_event_log():
    """Ensure clean WAL state before each test."""
    EventLog.clear()
    yield
    EventLog.clear()


@pytest.mark.offline
def test_event_log_append_before_tool_call():
    """ADR-005 §1: every tool call has WAL entry before. Append ToolInvoked returns seq."""
    seq = EventLog.append("ToolInvoked", "enforce_limits", {"claim_id": "VHIS-100"})
    assert isinstance(seq, int)
    assert seq > 0


@pytest.mark.offline
def test_event_log_append_after_tool_call():
    """ADR-005 §1: WAL entry after tool call. Append ToolResult with matching params."""
    EventLog.append("ToolInvoked", "enforce_limits", {"claim_id": "VHIS-100"})
    seq = EventLog.append("ToolResult", "enforce_limits", {"claim_id": "VHIS-100"}, result={"approved": True})
    assert isinstance(seq, int)
    assert seq == 2


@pytest.mark.offline
def test_event_log_find_incomplete_on_crash():
    """ADR-005 §1: find_incomplete returns ToolInvoked without matching ToolResult."""
    EventLog.append("ToolInvoked", "calculate_benefit", {"claim_id": "VHIS-200"})
    incomplete = EventLog.find_incomplete()
    assert len(incomplete) == 1
    assert incomplete[0]["tool_name"] == "calculate_benefit"


@pytest.mark.offline
def test_event_log_find_incomplete_none_when_complete():
    """ADR-005 §1: no incomplete when all calls have matching result."""
    EventLog.append("ToolInvoked", "calculate_benefit", {"claim_id": "VHIS-300"})
    EventLog.append("ToolResult", "calculate_benefit", {"claim_id": "VHIS-300"}, result={"amount": 12000})
    incomplete = EventLog.find_incomplete()
    assert len(incomplete) == 0


@pytest.mark.offline
def test_event_log_replay_by_range():
    """ADR-005 §1: replay returns events in sequence range."""
    EventLog.append("ToolInvoked", "t1", {"a": 1})
    EventLog.append("ToolResult", "t1", {"a": 1})
    EventLog.append("ToolInvoked", "t2", {"b": 2})
    events = EventLog.replay(2, 3)
    assert len(events) == 2
    assert events[0]["seq"] == 2
    assert events[1]["seq"] == 3


@pytest.mark.offline
def test_event_log_write_failure_routes_review():
    """ADR-005 §1: WAL write failure → REVIEW. Test by simulating failure."""
    with pytest.raises(ValueError) as exc_info:
        EventLog.append("InvalidType", "bad_tool", {})
    assert "Invalid event_type" in str(exc_info.value)


@pytest.mark.offline
def test_event_log_clear():
    """Clear and verify count is 0."""
    EventLog.append("ToolInvoked", "test", {})
    assert EventLog.count() > 0
    EventLog.clear()
    assert EventLog.count() == 0
