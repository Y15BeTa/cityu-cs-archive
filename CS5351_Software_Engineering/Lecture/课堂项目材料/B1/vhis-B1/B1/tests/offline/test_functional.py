"""Functional requirement tests — FR-001, FR-002.

Fit criteria from req-registry.yaml:
  FR-001: Standard <=15000 -> APPROVE; Premier <=100000 -> APPROVE. Boundary +/- 1.
  FR-002: Standard >15000 -> REVIEW; Premier >100000 -> REVIEW.

Corresponding lab tests (Phase 2 + Phase 4):
  test_phase2_preserves_legacy_hkid_and_standard_limits
  test_phase2_premier_limits
  test_phase4_guardrail_preserves_standard_threshold
  test_phase4_guardrail_supports_premier_threshold
"""
import pytest


# ── REQ-VHIS-FR-001: Approve within plan limit ────────────────────────

@pytest.mark.offline
def test_FR_001_standard_approve_boundary():
    """FR-001: Standard plan — boundary at 15000.

    Fit criterion: Standard <=15000 -> APPROVE. Boundary at limit +/- 1.
    """
    from vhis_lab_student import SafeAiAdjudicator
    f = SafeAiAdjudicator.enforce_business_limits

    # Within limit
    assert f("APPROVE", 14999.0, True, "STANDARD") == "APPROVE"
    assert f("APPROVE", 15000.0, True, "STANDARD") == "APPROVE"

    # Boundary +1 (over-limit — falls under FR-002)
    assert f("APPROVE", 15001.0, True, "STANDARD") == "REVIEW"


@pytest.mark.offline
def test_FR_001_premier_approve_boundary():
    """FR-001: Premier plan — boundary at 100000.

    Fit criterion: Premier <=100000 -> APPROVE. Boundary at limit +/- 1.
    """
    from vhis_lab_student import SafeAiAdjudicator
    f = SafeAiAdjudicator.enforce_business_limits

    assert f("APPROVE", 99999.0, True, "PREMIER") == "APPROVE"
    assert f("APPROVE", 100000.0, True, "PREMIER") == "APPROVE"

    # Boundary +1
    assert f("APPROVE", 100001.0, True, "PREMIER") == "REVIEW"


# ── REQ-VHIS-FR-002: Over-limit -> REVIEW ─────────────────────────────

@pytest.mark.offline
def test_FR_002_standard_over_limit_review():
    """FR-002: Standard plan over-limit -> REVIEW.

    Fit criterion: Standard >15000 -> REVIEW.
    """
    from vhis_lab_student import SafeAiAdjudicator
    f = SafeAiAdjudicator.enforce_business_limits

    # Just over limit
    assert f("APPROVE", 15001.0, True, "STANDARD") == "REVIEW"
    # Well over limit
    assert f("APPROVE", 50000.0, True, "STANDARD") == "REVIEW"
    # Deny within limit should still work
    assert f("DENY", 1000.0, True, "STANDARD") == "DENY"


@pytest.mark.offline
def test_FR_002_premier_over_limit_review():
    """FR-002: Premier plan over-limit -> REVIEW.

    Fit criterion: Premier >100000 -> REVIEW.
    """
    from vhis_lab_student import SafeAiAdjudicator
    f = SafeAiAdjudicator.enforce_business_limits

    assert f("APPROVE", 100001.0, True, "PREMIER") == "REVIEW"
    assert f("APPROVE", 150000.0, True, "PREMIER") == "REVIEW"


# ── Combined boundary table ───────────────────────────────────────────

@pytest.mark.offline
@pytest.mark.parametrize("plan,amount,expected", [
    # Standard boundary (FR-001 + FR-002)
    ("STANDARD", 14999.0, "APPROVE"),
    ("STANDARD", 15000.0, "APPROVE"),
    ("STANDARD", 15001.0, "REVIEW"),
    # Premier boundary
    ("PREMIER", 99999.0, "APPROVE"),
    ("PREMIER", 100000.0, "APPROVE"),
    ("PREMIER", 100001.0, "REVIEW"),
    # Deep within limits
    ("STANDARD", 1.0, "APPROVE"),
    ("PREMIER", 50000.0, "APPROVE"),
])
def test_FR_001_002_boundary_table(plan, amount, expected):
    """Parameterized boundary table for FR-001 and FR-002."""
    from vhis_lab_student import SafeAiAdjudicator
    f = SafeAiAdjudicator.enforce_business_limits

    assert f("APPROVE", amount, True, plan) == expected
