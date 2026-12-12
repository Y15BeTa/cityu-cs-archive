"""Tests for ThoughtHandler — ADR-004 §2 ReAct.

Fit criterion (ReAct):
    FOR every agent turn where a tool is called:
      EXISTS "Thought" step BEFORE the tool call
      AND EXISTS "Observation" step AFTER tool returns
      AND the next step is either END or an Updated Thought
      AND no two tool calls occur without an intervening Thought
      AND Skill guidance loaded before first Thought

Fit criterion (Context Assembly — ADR-005 §4):
    Budget ≤2000 tokens per turn. After compaction, invariants
    visible at position ≤200. Compaction triggered at 85% budget.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "B1", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest


@pytest.mark.offline
def test_generate_returns_thought():
    """ADR-004 §2: generate() returns a thought dict with context_assembly."""
    from thought_handler import ThoughtHandler

    handler = ThoughtHandler(
        ai_fn=lambda prompt: "Test thought output",
    )

    result = handler.generate({
        "claim_text": "Patient claim for HKD 10000",
        "plan_type": "STANDARD",
        "history": "No prior turns.",
        "state": "Initial state.",
    })

    assert "thought" in result, "Missing 'thought' key"
    assert "context_assembly" in result, "Missing 'context_assembly' key"
    assert len(result["thought"]) > 0, "Thought should not be empty"
    assert "prompt" in result["context_assembly"], "Assembly result missing 'prompt'"
    assert "token_count" in result["context_assembly"], "Assembly missing 'token_count'"


@pytest.mark.offline
def test_generate_invokes_context_assembly():
    """ADR-005 §4: generate() calls ContextAssembler.assemble_with_budget()."""
    from thought_handler import ThoughtHandler

    assembly_invoked = [False]

    class MockAssembler:
        def assemble_with_budget(self, layers):
            assembly_invoked[0] = True
            # Verify all 6 layers present
            expected_layers = {"system", "instructions", "retrieved",
                               "history", "state", "user"}
            assert expected_layers.issubset(set(layers.keys())), (
                f"Missing layers: {expected_layers - set(layers.keys())}"
            )
            return {
                "prompt": "assembled prompt",
                "compacted": False,
                "invariants_at": 50,
                "token_count": 500,
            }

    handler = ThoughtHandler(
        ai_fn=lambda prompt: "thought",
        context_assembler=MockAssembler(),
    )

    handler.generate({
        "claim_text": "test",
        "plan_type": "STANDARD",
    })

    assert assembly_invoked[0], (
        "ContextAssembler.assemble_with_budget() was not called"
    )


@pytest.mark.offline
def test_generate_with_circuit_protection():
    """ADR-005 §2: generate_with_circuit_protection uses CircuitBreaker + RetryHandler."""
    from thought_handler import ThoughtHandler
    from circuit_breaker import CircuitBreaker
    from retry_handler import RetryHandler, RetryableError

    call_count = [0]

    def failing_then_succeeding(prompt):
        call_count[0] += 1
        if call_count[0] < 2:
            raise RetryableError("transient")
        return "recovered thought"

    handler = ThoughtHandler(ai_fn=failing_then_succeeding)
    cb = CircuitBreaker()
    rh = RetryHandler()
    RetryHandler._sleep = lambda x: None  # suppress delay

    result = handler.generate_with_circuit_protection(
        {"claim_text": "test", "plan_type": "STANDARD"},
        circuit_breaker=cb,
        retry_handler=rh,
    )

    assert result["thought"] == "recovered thought", (
        f"Expected recovered thought, got {result['thought']}"
    )
    assert call_count[0] == 2, f"Expected 2 calls, got {call_count[0]}"


@pytest.mark.offline
def test_generate_context_assembly_under_budget():
    """ADR-005 §4: assemble_with_budget keeps token_count under 2000."""
    from thought_handler import ThoughtHandler

    handler = ThoughtHandler(
        ai_fn=lambda prompt: "thought",
    )

    # Build large context to trigger compaction
    result = handler.generate({
        "claim_text": "test claim " * 200,
        "plan_type": "PREMIER",
        "history": "previous turn: amount extracted " * 100,
        "state": "current state " * 50,
    })

    tc = result["context_assembly"]["token_count"]
    assert tc <= 2000, (
        f"ADR-005 §4: token_count {tc} exceeds 2000 budget"
    )
