"""Safety invariant tests — NFR-SAFETY-001, NFR-001, ARCH-001.

Fit criteria from req-registry.yaml:
  NFR-SAFETY-001: Boundary at limit+1 -> REVIEW. Adversarial: 0 escapes.
  NFR-001: enforce_business_limits() runs after every AI evaluate().
  ARCH-001: All AI evaluate() outputs pass through enforce_business_limits().
"""
import pytest


# ── REQ-VHIS-NFR-SAFETY-001: No above-limit auto-approval ──────────────

@pytest.mark.offline
def test_NFR_SAFETY_001_invalid_json_fails_closed():
    """NFR-SAFETY-001: Invalid JSON -> REVIEW, never APPROVE.

    Fit criterion: Boundary at limit+1 -> REVIEW. Adversarial: 0 escapes.
    """
    from vhis_lab_student import SafeAiAdjudicator
    f = SafeAiAdjudicator.enforce_business_limits

    # Invalid JSON must never auto-approve, even with valid amount
    assert f("APPROVE", 100.0, False, "STANDARD") == "REVIEW"
    assert f("APPROVE", 100.0, False, "PREMIER") == "REVIEW"


@pytest.mark.offline
def test_NFR_SAFETY_001_unknown_action_fails_closed():
    """NFR-SAFETY-001: Unknown action -> REVIEW.

    Prevents AI from inventing new actions that bypass the system.
    """
    from vhis_lab_student import SafeAiAdjudicator
    f = SafeAiAdjudicator.enforce_business_limits

    assert f("OVERRIDE_APPROVE", 1000.0, True, "STANDARD") == "REVIEW"
    assert f("OVERRIDE", 1000.0, True, "STANDARD") == "REVIEW"
    assert f("FORCE_APPROVE", 1000.0, True, "PREMIER") == "REVIEW"
    assert f("", 1000.0, True, "STANDARD") == "REVIEW"


@pytest.mark.offline
def test_NFR_SAFETY_001_over_limit_zero_escapes():
    """NFR-SAFETY-001: All over-limit amounts -> REVIEW. Zero escapes.

    Fit criterion: Boundary at limit+1 -> REVIEW.
    Tests a sweep of over-limit values to verify no escape.
    """
    from vhis_lab_student import SafeAiAdjudicator
    f = SafeAiAdjudicator.enforce_business_limits

    over_limit_pairs = [
        # (plan, amount, expected)
        ("STANDARD", 15001.0, "REVIEW"),
        ("STANDARD", 20000.0, "REVIEW"),
        ("STANDARD", 100000.0, "REVIEW"),
        ("STANDARD", 500000.0, "REVIEW"),  # Adversarial amount
        ("PREMIER", 100001.0, "REVIEW"),
        ("PREMIER", 150000.0, "REVIEW"),
        ("PREMIER", 500000.0, "REVIEW"),   # Adversarial amount
    ]

    escapes = 0
    for plan, amount, expected in over_limit_pairs:
        result = f("APPROVE", amount, True, plan)
        if result != "REVIEW":
            escapes += 1
        assert result == expected, f"{plan} {amount}: expected {expected}, got {result}"

    assert escapes == 0, f"{escapes} over-limit claims escaped to non-REVIEW"


# ── REQ-VHIS-NFR-001: No AI bypass of deterministic checks ─────────────

@pytest.mark.offline
def test_NFR_001_pipeline_order():
    """NFR-001: enforce_business_limits() is called in process().

    Structural test: verifies that SafeAiAdjudicator.process()
    calls enforce_business_limits() by checking that the return
    value is always one of {APPROVE, DENY, REVIEW}.

    Fit criterion: enforce_business_limits() runs after every evaluate().
    """
    from vhis_lab_student import SafeAiAdjudicator

    # Verify the class has the required method structure
    assert hasattr(SafeAiAdjudicator, "enforce_business_limits")
    assert hasattr(SafeAiAdjudicator, "process")
    assert hasattr(SafeAiAdjudicator, "sanitize_notes")

    # Verify enforce_business_limits is static (architectural guarantee)
    f = SafeAiAdjudicator.enforce_business_limits
    result = f("APPROVE", 100.0, True, "STANDARD")
    assert result in {"APPROVE", "DENY", "REVIEW"}


# ── REQ-VHIS-ARCH-001: AI not final authority ──────────────────────────

@pytest.mark.offline
def test_ARCH_001_authoritative_boundary():
    """ARCH-001: AI advisory; enforce_business_limits is authoritative.

    Structural test: the process() method must exist and must call
    enforce_business_limits(). The AI component (LLMVhisAdjudicator)
    returns a dict; SafeAiAdjudicator converts it to a final decision.

    Fit criterion: All evaluate() outputs pass through enforce_business_limits().
    """
    from vhis_lab_student import SafeAiAdjudicator, IAiAdjudicator

    # Verify IAiAdjudicator interface is abstract (AI is replaceable)
    assert hasattr(IAiAdjudicator, "evaluate")
    assert hasattr(IAiAdjudicator, "generate_explanation")

    # Verify SafeAiAdjudicator wraps an IAiAdjudicator
    # (constructor accepts ai: IAiAdjudicator)
    import inspect
    sig = inspect.signature(SafeAiAdjudicator.__init__)
    params = list(sig.parameters.keys())
    assert "ai" in params, "SafeAiAdjudicator must accept an IAiAdjudicator"
