# Trace Matrix — B3.1 Revision

> **Purpose**: New and updated traceability rows for B3.1. Extends B1 Trace Matrix (`vhis/docs/architecture/trace-matrix.md`), B2 Trace Matrix (`vhis/docs2/architecture/trace-matrix.md`), and B3 Trace Matrix (`vhis/docs3/architecture/trace-matrix.md`).
> **Source**: ADD-R Steps 5b, 6. NFR-002 split (T5).

## New REQ IDs — NFR-002 Split

| REQ ID | Type | Status | Architectural Consequence | Enforcing Component | Test / Evidence | Runtime Monitor |
|---|---|---|---|---|---|---|
| **NFR-002-A** | quality | new | Explanation path gets own context assembler — policy context only, no ReAct trace, history empty | `ExplanationContextAssembler.assemble_with_budget()` | Context content test: verify no ReAct trace in explanation context. Verify history is empty. | `explanation_context_token_count` |
| **NFR-002-B** | quality | new | Explanation must contain Diagnosis, Policy Limit, Decision sections with non-empty content | `ExplanationVerifier` — section gate | Section gate test: inject LLM output missing "Diagnosis:" label → gate fails → fallback. Inject output with empty Decision → gate fails. | `section_gate_fail_count` |
| **NFR-002-VOCAB** | quality | new | Substantive terms in explanation must be subset of policy vocabulary ∪ resolved facts. Hallucinated terms rejected. | `ExplanationVerifier` — vocabulary gate | Vocabulary gate test: inject "deductible" in LLM output → gate rejects → fallback without "deductible." Inject "co-payment" → gate rejects. | `vocabulary_gate_fail_count`, `hallucinated_term_count` |

## Updated REQ IDs — Existing, Revised

| REQ ID | Type | Status | Architectural Consequence | Enforcing Component (Updated) | Test / Evidence | Runtime Monitor |
|---|---|---|---|---|---|---|
| **NFR-002** (original) | quality | retained (validation) | Keep as end-to-end validation — measures faithfulness post-deployment | FaithfulnessMetric + AnswerRelevancyMetric (unchanged) | `test_NFR_002_explanation_quality_sem()` — must score ≥ 0.60 | `sem_score_below_threshold_count` |
| **INV-004** (updated) | invariant | revised | Explanation path never overrides decision path — NOW enforced by ExplanationVerifier on explanation path in addition to structural separation | `ExplanationVerifier` (explanation path gate) + architectural separation (decision ≠ explanation pipelines) | Structural review: confirm no function on decision path calls `generate_explanation()`. Confirm ExplanationVerifier runs on explanation path only. | `explanation_path_override_attempt_count` — MUST be 0 |
| **INV-009** (updated) | invariant | revised | Failure isolation — NOW per-path: separate CB/Retry for DecisionAdjudicator and ExplanationAdjudicator. Decision path failure does not open explanation CB. | `CircuitBreaker` (per-adjudicator instance) + `RetryHandler` (per-adjudicator instance) | Trigger 3 AI failures on explanation path → explanation CB opens. Assert: decision path CB remains closed. Assert: Policy Core still enforces. | `decision_cb_open_count`, `explanation_cb_open_count` (must be independent) |

## New Enforcing Component → REQ Mapping

| Enforcing Component (B3.1) | Enforces | Verification |
|---|---|---|
| `DecisionContextAssembler` | INV-011 (invariant visibility for decision path) | Decision context includes INV-001, INV-002 at ≤200 tokens |
| `ExplanationContextAssembler` | NFR-002-A (explanation context assembly) | Explanation context: policy-only, no ReAct trace, history empty |
| `ExplanationVerifier` | NFR-002-B (sections), NFR-002-VOCAB (vocabulary), ARCH-001 (explanation path) | Three deterministic gates. Fallback test. Vocabulary gate test. |
| `ExplanationCritic` | NFR-002 (reasoning quality, advisory) | Returns structured verdict. Runs only after Verifier passes. |
| `ExplanationLoopController` | INV-004 (bounded termination), NFR-002 (escalation) | Max 3 iterations. Exhaustion → HITL + fallback. |
| `DecisionAdjudicator` | ARCH-001 (decision path — unchanged) | Own CB/Retry. Independent from explanation path CB. |