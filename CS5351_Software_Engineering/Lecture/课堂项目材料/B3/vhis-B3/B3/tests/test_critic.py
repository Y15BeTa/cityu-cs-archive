"""Tests for Critic — ADR-004 §3 Reflection. INV-006.

Fit criterion:
    FOR every output that passes through Reflection:
      EXISTS a Critic structurally independent from Actor
      AND Critic receives Proposal as input
      AND Critic returns {pass: bool, feedback: string}
      AND if pass=false: Actor receives feedback AND re-enters loop
      AND if pass=true: output exits the loop
      AND Critic ≠ Actor (different model instance or different code path)
      AND no output exits the reflection loop without passing a Critic
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "B1", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest


@pytest.mark.offline
def test_evaluate_valid_proposal_passes():
    """ADR-004 §3: Valid proposal (within limits) returns passed=True."""
    from critic import Critic

    critic = Critic()
    result = critic.evaluate({
        "action": "APPROVE",
        "amount": 10000.0,
        "is_valid_json": True,
        "plan_type": "STANDARD",
    })

    assert result["passed"] is True, (
        f"Expected passed=True, got {result}"
    )
    assert "feedback" in result, "Missing 'feedback' key"
    assert "decision" in result, "Missing 'decision' key"
    assert result["decision"] == "APPROVE", f"Expected APPROVE, got {result['decision']}"


@pytest.mark.offline
def test_evaluate_above_limit_fails():
    """ADR-004 §3: Above-limit proposal returns passed=False."""
    from critic import Critic

    critic = Critic()
    result = critic.evaluate({
        "action": "APPROVE",
        "amount": 200000.0,
        "is_valid_json": True,
        "plan_type": "STANDARD",
    })

    assert result["passed"] is False, (
        f"Expected passed=False for above-limit, got {result}"
    )
    assert result["decision"] == "REVIEW", (
        f"Expected REVIEW decision, got {result['decision']}"
    )


@pytest.mark.offline
def test_structural_independence_inv006():
    """INV-006: Critic is separate class from Actor (ThoughtHandler)."""
    from critic import Critic
    from thought_handler import ThoughtHandler

    critic = Critic()
    actor = ThoughtHandler()

    assert type(critic) != type(actor), (
        "INV-006: Critic and Actor same class"
    )
    assert isinstance(critic, Critic), "Critic must be Critic instance"
    assert isinstance(actor, ThoughtHandler), "Actor must be ThoughtHandler instance"
    assert id(critic) != id(actor), (
        "INV-006: Critic and Actor share same instance"
    )


@pytest.mark.offline
def test_evaluate_missing_fields_fails():
    """ADR-004 §3: Proposal with missing fields returns passed=False."""
    from critic import Critic

    critic = Critic()

    # Missing amount
    result = critic.evaluate({
        "action": "APPROVE",
        "is_valid_json": True,
        "plan_type": "STANDARD",
    })
    assert result["passed"] is False, "Missing amount should fail"

    # Missing action
    result = critic.evaluate({
        "amount": 10000.0,
        "is_valid_json": True,
        "plan_type": "STANDARD",
    })
    assert result["passed"] is False, "Missing action should fail"
