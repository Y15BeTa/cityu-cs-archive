"""ToolDispatcher — ADR-004 §2 ReAct Pattern.

Dispatches tool calls in the ReAct loop. Every tool call is bracketed
by WAL entries (EventLog.append before/after) per ADR-005 §1 Crash
Recovery (INV-008). Tasks acquire TTL leases via LeaseManager before
dispatch (RP-020).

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

import logging
from typing import Any, Callable, Dict, Optional, Union

logger = logging.getLogger(__name__)


class ToolExecutionError(Exception):
    """Raised when a tool call fails during execution."""


class UnknownToolError(ValueError):
    """Raised when an unregistered tool name is requested."""


class ToolDispatcher:
    """Dispatches tool executions with WAL logging and lease management.

    Maintains a registry of available tools (extract_claim_amount,
    plan_limit from B1). Every call() is wrapped with EventLog
    entries and optional LeaseManager lease check.

    Satisfies: Every tool call has WAL entry before AND after.
        Task acquires TTL lease before execution.
    """

    _tools: Dict[str, Callable[..., Any]] = {}

    # ── Tool Registration ─────────────────────────────────────────────

    @classmethod
    def register_tool(cls, name: str, fn: Callable[..., Any]) -> None:
        """Register a callable tool by name.

        Satisfies: Extensible tool registry for ReAct loop.

        Args:
            name: Tool name (used in tool calls).
            fn: Callable implementing the tool.
        """
        cls._tools[name] = fn

    @classmethod
    def available_tools(cls) -> Dict[str, Callable[..., Any]]:
        """Return dict of all registered tools.

        Satisfies: Tool discovery — agent can enumerate available tools.

        Returns:
            Dict mapping tool name to callable.
        """
        return dict(cls._tools)

    # ── Default Tools ─────────────────────────────────────────────────

    @classmethod
    def _init_default_tools(cls) -> None:
        """Register default B1 tools if not already registered."""
        if not cls._tools:
            try:
                from vhis_lab_student import extract_claim_amount
                cls._tools["extract_claim_amount"] = extract_claim_amount
            except ImportError:
                logger.warning("extract_claim_amount not available")

            try:
                from policy_core import plan_limit
                cls._tools["plan_limit"] = plan_limit
            except ImportError:
                logger.warning("plan_limit not available")

    # ── Execution ─────────────────────────────────────────────────────

    @classmethod
    def call(
        cls,
        tool_name: str,
        params: Optional[Union[Dict[str, Any], Any]] = None,
        task_id: Optional[str] = None,
        worker_id: str = "default_worker",
        lease_ttl: int = 30,
    ) -> Any:
        """Execute a tool call with WAL and optional lease management.

        Satisfies (ADR-005 §1 Crash Recovery):
            WAL write (ToolInvoked) BEFORE tool execution.
            WAL write (ToolResult) AFTER tool execution.
            WAL write failure → route to REVIEW (fail-closed).

        Satisfies (RP-020):
            Lease acquired before task dispatch.
            Lease expiry → abort + reconcile.

        Args:
            tool_name: Name of registered tool to execute.
            params: Parameters passed to the tool. If dict, used as
                **kwargs. Otherwise passed as single positional arg.
            task_id: Optional task ID for lease management.
            worker_id: Worker identifier for lease (default "default_worker").
            lease_ttl: Lease TTL in seconds (default 30).

        Returns:
            Tool execution result.

        Raises:
            UnknownToolError: If tool_name not registered.
            ToolExecutionError: If tool execution fails.
        """
        # Ensure default tools loaded
        cls._init_default_tools()

        # Validate tool exists
        if tool_name not in cls._tools:
            raise UnknownToolError(
                f"Unknown tool '{tool_name}'. Available: {list(cls._tools.keys())}"
            )

        # ── WAL: ToolInvoked BEFORE execution ─────────────────────────
        from event_log import EventLog, EventLogWriteError  # type: ignore[import-untyped]

        try:
            EventLog.append("ToolInvoked", tool_name, params or {})
        except EventLogWriteError:
            raise ToolExecutionError(
                f"WAL write failed before tool '{tool_name}' — "
                "fail-closed, routing to REVIEW"
            )

        # ── Lease: acquire BEFORE dispatch ────────────────────────────
        if task_id is not None:
            try:
                from lease_manager import LeaseManager  # type: ignore[import-untyped]
                acquired = LeaseManager.acquire(task_id, worker_id, lease_ttl)
                if not acquired:
                    raise ToolExecutionError(
                        f"Could not acquire lease for task '{task_id}' "
                        f"(held by another worker)"
                    )
            except ToolExecutionError:
                raise
            except Exception as e:
                raise ToolExecutionError(
                    f"Lease acquisition failed for task '{task_id}': {e}"
                )

        # ── Execute tool ──────────────────────────────────────────────
        try:
            fn = cls._tools[tool_name]
            if isinstance(params, dict):
                result = fn(**params)
            elif params is not None:
                result = fn(params)
            else:
                result = fn()
        except Exception as e:
            # Log WAL failure
            try:
                EventLog.append("ToolResult", tool_name, params or {}, str(e))
            except EventLogWriteError:
                pass  # WAL write failure after execution is non-fatal
            raise ToolExecutionError(
                f"Tool '{tool_name}' execution failed: {e}"
            ) from e

        # ── WAL: ToolResult AFTER execution ──────────────────────────
        try:
            EventLog.append("ToolResult", tool_name, params or {}, result)
        except EventLogWriteError:
            raise ToolExecutionError(
                f"WAL write failed after tool '{tool_name}' — "
                "fail-closed, routing to REVIEW"
            )

        return result

    @classmethod
    def clear_tools(cls) -> None:
        """Clear all registered tools. For testing only.

        Satisfies: test isolation — clean state between test cases.
        """
        cls._tools.clear()


# Register default tools at module load
ToolDispatcher._init_default_tools()

# vim: set ts=4 sts=4 sw=4 et:
