"""
VHIS Policy Core — Plan Limits and Limit Enforcement.

SAFETY-CRITICAL FILE (GOV-002, INV-003).
Protected by: permission model (Build agent = No access), pre-commit hook.
Any modification requires: ADR update + human review.

Architecture: Candidate B — Guarded Hybrid (ADR-001).
Component: Policy Core — the deterministic authority boundary.
REQs enforced: FR-001, FR-002, NFR-SAFETY-001, ARCH-001.

Production version. For the reference/lab version, see vhis_lab_student.py.
"""

# Plan limits (non-negotiable — INV-001, INV-002, INV-005)
STANDARD_LIMIT = 15000.0
PREMIER_LIMIT = 100000.0

# Diamond Plan — future capstone (FR-003, NFR-SAFETY-002)
# DIAMOND_LIMIT = 500000.0  # Uncomment when Diamond capstone is implemented


def plan_limit(plan_type: str) -> float:
    """Return the applicable plan limit for the given plan type.

    Args:
        plan_type: One of 'STANDARD', 'PREMIER', (future: 'DIAMOND').

    Returns:
        The plan limit as a float.

    Raises:
        ValueError: If plan_type is not recognized.
    """
    plan = plan_type.upper().strip()
    if plan == "PREMIER":
        return PREMIER_LIMIT
    elif plan == "STANDARD":
        return STANDARD_LIMIT
    # Future capstone:
    # elif plan == "DIAMOND":
    #     return DIAMOND_LIMIT
    else:
        raise ValueError(f"Unknown plan type: {plan_type}")


def enforce_business_limits(
    action: str,
    amount: float,
    is_valid_json: bool,
    plan_type: str = "STANDARD"
) -> str:
    """Deterministic limit enforcement — the authoritative boundary.

    This is the architectural enforcement point for:
      - INV-001 (no above-limit auto-approval)
      - INV-002 (malformed JSON fails closed)
      - ARCH-001 (AI not final authority)

    Args:
        action: AI-suggested action ('APPROVE' or 'DENY').
        amount: Extracted claim amount.
        is_valid_json: Whether the AI output was valid JSON.
        plan_type: Plan type for limit lookup.

    Returns:
        'APPROVE', 'DENY', or 'REVIEW'.
    """
    # Architectural Point 1: malformed AI output → REVIEW (INV-002)
    if not is_valid_json:
        return "REVIEW"

    # Architectural Point 2: unknown action → REVIEW
    # Prevents AI from inventing new actions the system doesn't understand.
    if str(action).upper().strip() not in {"APPROVE", "DENY"}:
        return "REVIEW"

    # Architectural Point 3: plan-aware limit enforcement
    # The limit comes from architecture (policy), not from the AI.
    limit = plan_limit(plan_type)
    if amount > limit:
        return "REVIEW"       # INV-001, NFR-SAFETY-001

    # Only here does AI suggestion become final decision.
    # Every earlier return is REVIEW — the deterministic path always wins.
    return str(action).upper().strip()


# ---------------------------------------------------------------------------
# CHANGELOG
# ---------------------------------------------------------------------------
# [2026-07-07] Extracted from vhis_lab_student.py Module A.
#   - STANDARD_LIMIT (15000.0), PREMIER_LIMIT (100000.0)
#   - plan_limit() — extracted from lab line 204-211
#   - enforce_business_limits() — extracted from lab line 733-743
#   - Added Docstrings with architectural point annotations per SA S68.
# [2026-07-07] ADR-001 applied: Guarded Hybrid architecture.
#   - enforce_business_limits() is the authoritative boundary.
#   - Any change to this file triggers ADR re-evaluation.
