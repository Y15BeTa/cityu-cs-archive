# ADR-005 Revision — B3.1 Explanation Faithfulness Gap

| Field | Value |
|---|---|
| **Status** | Proposed |
| **Date** | 2026-07-26 |
| **Supersedes** | ADR-005 (Harness Engineering) |
| **Built on** | ADR-001 (Guarded Hybrid B1), ADR-004 (Agent Engineering B2) |

## Trigger

| Field | Value |
|---|---|
| **Test** | `test_NFR_002_explanation_quality_sem` |
| **Result** | Faithfulness score 0.57 — below 0.60 threshold |
| **Hallucinated Terms** | "annual limit", "deductible", "co-payment" — none present in policy context |
| **Classification** | Architecture gap — not a code bug. All 93 structural tests pass. Coding agent followed ADR-005 exactly. |

## Gap Drivers

| # | Category | Evidence |
|---|---|---|
| 1 | Path gap | LLM output reaches consumer with no deterministic override on explanation path. Decision path has `enforce_business_limits()`; explanation path has nothing. |
| 2 | Element cardinality mismatch | One `ContextAssembler` serves both decision and explanation paths with different content policies. |
| 3 | REQ type mismatch | NFR-002 is evaluative only — `enforcing_component` names test tools (FaithfulnessMetric, AnswerRelevancyMetric), not SA elements. |
| 4 | Pattern under-application | ARCH-001 ("AI not final authority") applied to decision path only — not instantiated on explanation path. |
| 5 | Bound absence | No iteration cap or escalation target on non-deterministic explanation quality path. |

## Transformations Applied

| T | Transformation | Applied To | Result | Structural Guarantee |
|---|---|---|---|---|
| T1 | Split Element | `ContextAssembler` (1 element, 2 paths) → `DecisionContextAssembler` + `ExplanationContextAssembler`. Shared CB/Retry on `LLMVhisAdjudicator` → separate per adjudicator. | Each path gets own context with different content policy. Each adjudicator has independent resilience. | Decision path and explanation path context assembly are independently verifiable. CB failure on one path does not affect the other. |
| T2 | Add Deterministic Gate | Explanation path (LLM → consumer) | `ExplanationVerifier` — three deterministic gates: section gate (labels present, non-empty), vocabulary gate (terms ⊆ policy vocabulary ∪ resolved facts), instantiation gate (claim-specific values). On failure → template fallback from resolved facts. | No explanation reaches consumer without passing all three gates. Fallback always faithful — uses resolved facts, zero LLM. |
| T3 | Add Bounded Loop | Explanation path (after deterministic gate) | `ExplanationCritic` + `ExplanationLoopController` — max 3 iterations total (Verifier pass + Critic fail counts). Verifier runs first (deterministic, cheap), Critic runs second (LLM-based, judges reasoning). On exhaustion → escalate to HITL with template fallback. | Bounded loop guarantees termination. Structured failure reason guides targeted regeneration. Escalation prevents silent failure. |
| T4 | Instantiate Pattern on New Path | ARCH-001 on explanation path | `ExplanationVerifier` as deterministic override on explanation path — same "AI not final authority" pattern as `enforce_business_limits()` on decision path. | ARCH-001 satisfied on both paths. Different checks (vocabulary vs amount), same pattern. |
| T5 | Split REQ | NFR-002 → NFR-002-A (context), NFR-002-B (sections), NFR-002-VOCAB (vocabulary) | Each sub-REQ names an enforcing component. Original NFR-002 remains as validation. | Every explanation quality concern has an architectural enforcement point — not just post-hoc measurement. |

## New Architectural Guarantees

1. No explanation reaches consumer without passing three deterministic gates (section, vocabulary, instantiation)
2. Template fallback always produces faithful output from resolved facts — zero hallucination risk, always available
3. Bounded loop guarantees termination: max 3 iterations, escalate to HITL on exhaustion
4. Explanation path and decision path have independent context assemblers with different content policies
5. Explanation path and decision path have independent circuit breaker + retry — failure isolation per path
6. Vocabulary gate rejects any substantive term not present in policy vocabulary ∪ resolved facts
7. Verifier runs before Critic — deterministic checks first, LLM-based reasoning second

## Re-Open Triggers

| Trigger | Threshold |
|---|---|
| ExplanationVerifier template-fallback rate > 10% | LLM explanation quality too low — re-evaluate prompt design |
| ExplanationCritic reject rate > 50% across 100 explanations | Reasoning quality below acceptable threshold |
| Bounded loop exhaustion rate > 5% | Escalation volume unsustainable — reconsider iteration cap |
| Faithfulness score < 0.60 after B3.1 deployment | Revision did not fix the gap — re-open entire ADR-005 |

## Consequences

| Easier | Harder |
|---|---|
| Explanation path now has same architectural rigor as decision path | Two separate context assemblers with different content policies — integration complexity |
| Template fallback guarantees availability — explanation always produced | Bounded loop adds latency on explanation path (max 3 LLM calls) |
| ARCH-001 satisfied on both paths — consistent governance | Separate CB/Retry instances double the resilience configuration surface |
| NFR-002 split makes every concern independently verifiable | Three sub-REQs to maintain instead of one |