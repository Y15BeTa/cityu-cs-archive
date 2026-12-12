"""Tests for ToolDispatcher — ADR-004 §2 ReAct. ADR-005 §1 Crash Recovery.

Fit criterion (ReAct):
    FOR every agent turn where a tool is called:
      EXISTS "Thought" step BEFORE the tool call
      AND EXISTS "Observation" step AFTER tool returns
      AND the next step is either END or an Updated Thought
      AND no two tool calls occur without an intervening Thought

Fit criterion (Crash Recovery — ADR-005 §1):
    Every tool call has WAL entry before AND after.
    WAL write failure → claim routes to REVIEW (fail-closed).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "B1", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest


@pytest.mark.offline
def test_call_registered_tool():
    """ADR-004 §2: call() executes registered tool and returns result."""
    from tool_dispatcher import ToolDispatcher

    ToolDispatcher.clear_tools()

    # Register a test tool
    ToolDispatcher.register_tool("double", lambda x: x * 2)

    result = ToolDispatcher.call("double", {"x": 21})
    assert result == 42, f"Expected 42, got {result}"


@pytest.mark.offline
def test_call_unknown_tool_raises():
    """ADR-004 §2: call() with unknown tool name raises UnknownToolError."""
    from tool_dispatcher import ToolDispatcher, UnknownToolError

    ToolDispatcher.clear_tools()

    with pytest.raises(UnknownToolError, match="Unknown tool"):
        ToolDispatcher.call("nonexistent_tool")


@pytest.mark.offline
def test_wal_invoked_before_and_after():
    """ADR-005 §1: Every tool call has WAL entry before AND after."""
    from tool_dispatcher import ToolDispatcher
    from event_log import EventLog

    ToolDispatcher.clear_tools()
    EventLog.clear()

    ToolDispatcher.register_tool("identity", lambda x: x)
    ToolDispatcher.call("identity", {"x": 42})

    events = EventLog.get_events()
    assert len(events) == 2, f"Expected 2 WAL events, got {len(events)}"

    # First event: ToolInvoked
    assert events[0]["event_type"] == "ToolInvoked", (
        f"Expected ToolInvoked first, got {events[0]['event_type']}"
    )
    assert events[0]["tool_name"] == "identity"

    # Second event: ToolResult
    assert events[1]["event_type"] == "ToolResult", (
        f"Expected ToolResult second, got {events[1]['event_type']}"
    )
    assert events[1]["tool_name"] == "identity"
    assert events[1]["result"] == 42, (
        f"Expected result 42, got {events[1]['result']}"
    )


@pytest.mark.offline
def test_lease_acquired_before_dispatch():
    """RP-020: Lease acquired before task dispatch."""
    from tool_dispatcher import ToolDispatcher
    from lease_manager import LeaseManager
    from event_log import EventLog

    ToolDispatcher.clear_tools()
    EventLog.clear()
    LeaseManager.clear()

    ToolDispatcher.register_tool("echo", lambda x: x)

    result = ToolDispatcher.call(
        "echo", {"x": "hello"},
        task_id="task-001",
        worker_id="test-worker",
        lease_ttl=30,
    )

    assert result == "hello", f"Expected 'hello', got {result}"

    # Verify lease was acquired
    valid = LeaseManager.is_valid("task-001", "test-worker")
    assert valid is True, (
        "Lease should be valid after dispatch"
    )


@pytest.mark.offline
def test_available_tools():
    """ADR-004 §2: available_tools() returns registered tools."""
    from tool_dispatcher import ToolDispatcher

    ToolDispatcher.clear_tools()
    ToolDispatcher.register_tool("fn_a", lambda: "a")
    ToolDispatcher.register_tool("fn_b", lambda: "b")

    tools = ToolDispatcher.available_tools()
    assert "fn_a" in tools, "fn_a should be in available tools"
    assert "fn_b" in tools, "fn_b should be in available tools"
    assert len(tools) == 2, f"Expected 2 tools, got {len(tools)}"
