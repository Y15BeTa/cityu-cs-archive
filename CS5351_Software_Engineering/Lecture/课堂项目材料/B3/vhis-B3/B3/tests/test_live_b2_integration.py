"""Live integration tests — B2 agent modules calling real LLM.

Requires: AZURE_FOUNDRY_BASE_URL, AZURE_INFERENCE_CREDENTIAL.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "B1", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest


def _has_creds():
    return bool(os.getenv("AZURE_FOUNDRY_BASE_URL") and os.getenv("AZURE_INFERENCE_CREDENTIAL"))


@pytest.mark.live
def test_thought_handler_live_generate():
    """B2: ThoughtHandler.generate() with real LLM."""
    if not _has_creds():
        pytest.skip("Azure credentials missing")

    from thought_handler import ThoughtHandler

    handler = ThoughtHandler()

    result = handler.generate({
        "claim_text": "Patient: Mr. Chan, Plan: Standard VHIS, "
                      "Diagnosis: Acute Appendicitis, Total Cost: HKD 12000",
        "plan_type": "STANDARD",
        "history": "",
        "state": "Initial review.",
    })

    assert "thought" in result, f"Missing thought: {result}"
    assert len(result["thought"]) > 0, "Empty thought"
    assert result["thought"] != "[Thought generation error:", (
        f"LLM call failed: {result['thought']}"
    )
    print(f"\nThought generated ({len(result['thought'])} chars): "
          f"{result['thought'][:200]}...")


@pytest.mark.live
def test_thought_handler_with_circuit_breaker():
    """B2: ThoughtHandler.generate_with_circuit_protection with real LLM."""
    if not _has_creds():
        pytest.skip("Azure credentials missing")

    from thought_handler import ThoughtHandler
    from circuit_breaker import CircuitBreaker
    from retry_handler import RetryHandler

    handler = ThoughtHandler()
    cb = CircuitBreaker()
    rh = RetryHandler()

    result = handler.generate_with_circuit_protection(
        {
            "claim_text": "Patient: Ms. Lee, Plan: Premier VHIS, "
                          "Diagnosis: Cardiac catheterisation, Total Cost: HKD 85000",
            "plan_type": "PREMIER",
            "history": "",
            "state": "Initial review.",
        },
        circuit_breaker=cb,
        retry_handler=rh,
    )

    assert "thought" in result, f"Missing thought: {result}"
    assert len(result["thought"]) > 0, "Empty thought"
    assert cb.state() == "CLOSED", (
        f"Circuit breaker should remain CLOSED on success, got {cb.state()}"
    )
    print(f"\nThought via CB+Retry ({len(result['thought'])} chars): "
          f"{result['thought'][:200]}...")


@pytest.mark.live
def test_tool_dispatcher_live_b1_tools():
    """B2: ToolDispatcher with real B1 tools (extract_claim_amount, plan_limit)."""
    if not _has_creds():
        pytest.skip("Azure credentials missing")

    from tool_dispatcher import ToolDispatcher
    from event_log import EventLog

    EventLog.clear()

    # extract_claim_amount
    amount = ToolDispatcher.call("extract_claim_amount", {
        "claim_text": "Total Cost: HKD 12000"
    })
    assert amount == 12000.0, f"Expected 12000.0, got {amount}"

    # plan_limit
    limit = ToolDispatcher.call("plan_limit", {"plan_type": "PREMIER"})
    assert limit == 100000.0, f"Expected 100000.0, got {limit}"

    limit = ToolDispatcher.call("plan_limit", {"plan_type": "STANDARD"})
    assert limit == 15000.0, f"Expected 15000.0, got {limit}"

    # Verify WAL entries
    events = EventLog.get_events()
    assert len(events) == 6, f"Expected 6 WAL events, got {len(events)}"
    assert all(e["event_type"] == "ToolResult" for e in events[1::2]), (
        "Every second event should be ToolResult"
    )
    print(f"\nTool calls logged: {len(events)} WAL events")


@pytest.mark.live
def test_critic_live_with_idempotency():
    """B2: Critic.evaluate() with IdempotencyCache integration."""
    if not _has_creds():
        pytest.skip("Azure credentials missing")

    from critic import Critic
    from idempotency_cache import IdempotencyCache

    IdempotencyCache.clear()
    critic = Critic()

    # First evaluation — should call enforce_business_limits
    result1 = critic.evaluate({
        "action": "APPROVE",
        "amount": 12000.0,
        "is_valid_json": True,
        "plan_type": "STANDARD",
    })
    assert result1["passed"] is True, f"Expected pass: {result1}"

    # Second evaluation with same params — should hit cache
    result2 = critic.evaluate({
        "action": "APPROVE",
        "amount": 12000.0,
        "is_valid_json": True,
        "plan_type": "STANDARD",
    })
    assert result2["passed"] is True, f"Expected pass from cache: {result2}"

    print(f"\nCritic pass (cached): {result2['feedback']}")
