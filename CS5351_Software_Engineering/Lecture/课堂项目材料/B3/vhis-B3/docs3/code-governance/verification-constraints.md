# Verification Constraints — B3 Code Generation

> **Purpose**: Test requirements the coding agent must satisfy before generated code is considered complete.
> **Consumed by**: Build agent (before submitting), Verification agent (compliance check), Human reviewer (gate)

---

## Fit Criterion Coverage

| Constraint | Rationale |
|---|---|
| Every fit criterion from ADR-005 must have at least one test | ADR-005 defines measurable fit criteria for Crash Recovery, Resilience, Deployment Safety, and Context Assembly. No test → no evidence the criterion is satisfied. |
| Every test references the fit criterion it verifies | `def test_wal_before_tool_call(): """ADR-005 §1: every tool call has WAL entry before AND after."""` |

## Invariant Coverage

| Constraint | Rationale |
|---|---|
| Every invariant (INV-001 through INV-011) must have at least one failing test | Tests must FAIL when the invariant is violated. A test that always passes proves nothing. |
| Every invariant test references the invariant ID | `def test_over_limit_auto_approve_blocked(): """INV-001."""` |

## Regression

| Constraint | Rationale |
|---|---|
| Every new design round runs all previous rounds' test suites — no regression | B3 must pass B1 tests. Architecture evolution must not break previous constraints. |
| Regression test run is a gate before code is considered complete | Run `pytest vhis/B1/tests/ -m offline`. All must pass. |

## Test Location

| Constraint | Rationale |
|---|---|
| B3 tests live in `vhis/B3/tests/` — separate from B1 tests | B1 tests are immutable baseline. B3 tests verify B3-specific constraints. |
| Each test module corresponds to one architectural element | `test_event_log.py` tests EventLog. `test_circuit_breaker.py` tests CircuitBreaker. |