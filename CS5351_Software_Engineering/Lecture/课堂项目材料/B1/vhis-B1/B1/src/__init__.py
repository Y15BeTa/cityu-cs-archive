"""
VHIS Implementation — Guarded Hybrid Architecture.

Architecture: Candidate B (ADR-001).
Source: vhis_lab_student.py (baseline reference).

Module map:
    policy_core — Plan limits and limit enforcement (safety-critical, protected)
    review_checkpoint — Per-workflow review state (from memory design)
    vhis_lab_student — Full reference implementation with phase gates

To import the production policy core:
    from src.policy_core import STANDARD_LIMIT, PREMIER_LIMIT, plan_limit
    from src.policy_core import enforce_business_limits  # authoritative boundary
"""
