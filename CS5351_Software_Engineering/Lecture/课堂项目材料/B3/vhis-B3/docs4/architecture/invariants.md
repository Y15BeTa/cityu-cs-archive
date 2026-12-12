# Invariant Register — B3.1 Revision

> **Purpose**: Updated enforcing components for existing invariants affected by B3.1 transformations. No new invariant IDs are created; existing invariants gain new enforcement points on the explanation path.
> **Source**: ADD-R Transformations T1–T4. Extends B1 Invariant Register, B2 Invariant Register, and B3 Invariant Register.
> **Created**: 2026-07-26

## Updated Invariants

### INV-004: Explanation Path Never Overrides Decision Path (UPDATED)

| Field | Value |
|---|---|
| **Statement** | The explanation path shall never override or influence the final policy result. (Unchanged from B1.) |
| **Source Requirement** | NFR-001, NFR-002 (unchanged) |
| **Enforcing Component (B3.1)** | (1) Architectural separation: Decision Path (`evaluate()` → JSON parse → Policy Core) and Explanation Path (`generate_explanation()` → ExplanationVerifier → ExplanationCritic → SEM1/SEM2) are independent pipelines. (2) `ExplanationVerifier` — deterministic gate on explanation path enforces ARCH-001. Explanation path output never feeds back into decision pipeline. (3) `ExplanationContextAssembler` — explanation context contains policy context ONLY, no ReAct trace, no decision reasoning. |
| **Verification Method** | Structural code review: confirm no function on the Decision Path calls `generate_explanation()` or reads explanation output. Confirm ExplanationVerifier runs on explanation path only. Confirm ExplanationContextAssembler does not receive ReAct trace or decision variables. |
| **Fallback if Violated** | None — structural guarantee. If violated, the architecture has been altered. Operational fallback: reject the change at design review. |

**Change from B3**: Two new enforcing components added — `ExplanationVerifier` (T2, T4) and `ExplanationContextAssembler` (T1). These reinforce the path separation that was previously enforced only by architectural convention (no code path exists that reads explanation output into decision path).

### INV-009: Failure Isolation — No Cascade (UPDATED)

| Field | Value |
|---|---|
| **Statement** | Failure in one component shall not cascade to others. Circuit breaker isolates failing AI calls. Policy Core shall never be degraded. (Unchanged from B3.) |
| **Source Requirement** | NFR-001, ARCH-001 (unchanged) |
| **Enforcing Component (B3.1)** | `CircuitBreaker` + `RetryHandler` — NOW per-adjudicator instance: `DecisionAdjudicator` has own CB/Retry; `ExplanationAdjudicator` has own CB/Retry. Decision CB open does not affect explanation CB. `PolicyCore.enforce_business_limits()` — never degraded (unchanged). |
| **Verification Method** | Trigger 3 AI failures on explanation path → explanation CB opens. Assert: decision path CB remains closed. Assert: Policy Core still enforces limits. Trigger 3 AI failures on decision path → decision CB opens. Assert: explanation path CB remains closed. |
| **Fallback if Violated** | If CB on one path cascades to the other → escalate to P0. Route both paths to REVIEW. Re-open ADR-005. |

**Change from B3**: Shared CB/Retry replaced by per-path instances (T1). This is the architectural consequence of splitting `LLMVhisAdjudicator` into `DecisionAdjudicator` + `ExplanationAdjudicator`. The invariant statement is unchanged; the enforcement is stronger.

## Unchanged Invariants (B3.1 reaffirms)

| Invariant | Statement | B3 Enforcing Component | B3.1 Status |
|---|---|---|---|
| INV-001 | No above-limit auto-approval | `SafeAiAdjudicator.enforce_business_limits()` | Unchanged (FROZEN) |
| INV-002 | Malformed JSON fails closed | `clean_json_text()` → `enforce_business_limits()` | Unchanged (FROZEN) |
| INV-003 | AI shall not mutate safety-critical files without ADR | Permission model + pre-write hook | Unchanged (FROZEN) |
| INV-005 | Prompt injection neutralized pre-model | `SafeAiAdjudicator.sanitize_notes()` | Unchanged (FROZEN) |
| INV-006 | Critic structurally independent from Actor | Separate critic role + hook | Unchanged (FROZEN). New `ExplanationCritic` added on explanation path (T3) — same pattern, different Critic. |
| INV-007 | Memory retrieval path blocked from decision path | Permission (memory path blocked) | Unchanged (FROZEN) |
| INV-008 | Agent state survives process restart | EventLog + IdempotencyCache | Unchanged (FROZEN). Explanation path uses same WAL via ToolDispatcher. |
| INV-010 | Model change requires evaluation gate | Deployment pipeline + hook | Unchanged (FROZEN) |
| INV-011 | Critical invariants visible regardless of context position | ContextAssembler | Unchanged (FROZEN). New `DecisionContextAssembler` and `ExplanationContextAssembler` both respect invariant visibility rule. |