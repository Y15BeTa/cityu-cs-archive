# Structural Constraints — B3 Code Generation

> **Purpose**: Orthogonal rules the coding agent must obey when implementing any B3 architectural element. These apply regardless of which B1/B2 element is being extended.
> **Consumed by**: Build agent (read before generating code), Verification agent (check against generated code)

---

## Module Organization

| Constraint | Rationale |
|---|---|
| Each B3 architectural element maps to exactly one module in `vhis/B3/src/` | Prevents monolithic files that mix concerns. EventLog, CircuitBreaker, and ContextAssembler must be separate modules. |
| Module name matches the architectural element name | `event_log.py` implements EventLog. `circuit_breaker.py` implements CircuitBreaker. Traceable from architecture to code. |

## Extension, Never Replacement

| Constraint | Rationale |
|---|---|
| New design rounds extend the previous round's code baseline — never delete, never replace | B1 (`vhis/B1/src/`) is immutable. B3 wraps or extends B1/B2 elements; it never deletes or replaces baseline code. |
| New elements wrap or extend existing elements via import, composition, or inheritance — never by modifying the original file | `CircuitBreaker` wraps `LLMVhisAdjudicator._call_model()` via import. It does not modify `vhis_lab_student.py`. |

## Traceability

| Constraint | Rationale |
|---|---|
| Every new module's docstring references the ADR-005 section and invariant it implements | `"""Implements ADR-005 §1 Crash Recovery. Enforces INV-008."""` — reviewer can trace from code to architecture without opening ADR. |
| Every function references the fit criterion it satisfies | `"""Satisfies: every tool call has WAL entry before AND after."""` — trace from code to constraint. |

## Authority Boundaries

| Constraint | Rationale |
|---|---|
| No new code bypasses Policy Core | `enforce_business_limits()` is the final authority. B3 mechanisms wrap tool calls but never skip or replace Policy Core. |
| No new code writes to decision path from memory path | INV-007: EpisodicMemoryStore retrieval is read-only. Any new memory-related code must respect this boundary. |