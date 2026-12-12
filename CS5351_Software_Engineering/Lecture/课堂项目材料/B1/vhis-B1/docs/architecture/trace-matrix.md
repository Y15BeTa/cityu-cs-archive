# Trace Matrix

> **Purpose** (SA S56): *"Traceability is strongest when requirements, structures, tests, and monitors are linked in one matrix."*
>
> Answers: *"Where is this requirement actually enforced?"*
>
> **Source:** `req-registry.yaml` + SA S56 + SA S63

## Column Legend

| Column | Meaning | Source |
|---|---|---|
| REQ ID | Requirement identifier from `req-registry.yaml` | req-registry.yaml |
| Type | functional / invariant / quality / security / governance / architectural / performance / cost / availability / robustness | req-registry.yaml |
| Status | implemented / conceptual / future_capstone / proposed | req-registry.yaml |
| Architectural Consequence | What changes in the architecture because of this requirement? | SA S56 |
| Enforcing Component | Where in the Candidate B diagram is this enforced? | SA S41B + SA S74 + req-registry.yaml |
| Test / Evidence | Existing lab test OR fit criterion (if not yet implemented) | lab file + req-registry.yaml |
| Runtime Monitor | What live metric verifies this continuously? | SA S56 + SA S63 + 🟡 inferred |

## Marker Legend

| Marker | Meaning |
|---|---|
| *(none)* | Verbatim or structurally identical to deck content |
| 🟡 | Inferred from deck content — see rationale inline |
| 🔵 | Not in any deck — constructed from pattern or necessity |

---

## GROUP A — Implemented in Lab (Phase 1-2, 4, 5)

| REQ ID | Type | Status | Architectural Consequence | Enforcing Component | Test / Evidence | Runtime Monitor |
|---|---|---|---|---|---|---|
| **FR-001** | functional | implemented | Deterministic limit check — system decides APPROVE/DENY/REVIEW based on numeric threshold | Policy Core (Candidate B) / `EvolvedVhisAdjudicator.route()` (Phase 1-2) | `test_phase2_preserves_legacy_hkid_and_standard_limits` `test_phase4_guardrail_preserves_standard_threshold` — boundary ±1 tests | 🟡 `auto_approve_count` |
| **FR-002** | functional | implemented | Review path — over-limit claims fork to human REVIEW | Policy Core — `amount > limit` branch | `test_phase2_premier_limits` (105000→REVIEW) `test_phase4_guardrail_*_threshold` (15001→REVIEW, 105000→REVIEW) | `review_queue_count` *(verbatim SA S63)* |
| **NFR-001** | invariant | implemented | Advisory→authoritative pipeline — AI output must never skip the deterministic check | Policy Core — pipeline position (last stage before Decision/REVIEW fork) | `test_phase4_integration_cage_adversarial_fuzzing` — proves `process()` wraps `evaluate()` with `enforce_business_limits()` | 🟡 `ai_outputs_skipping_enforce` — MUST be 0 |
| **NFR-002** | quality | implemented | Separate explanation subsystem — quality evaluated independently | FaithfulnessMetric + AnswerRelevancyMetric + section checks | `test_phase5_deepeval_semantic_oracle` `test_phase5_structural_explanation_requirements` | 🟡 `sem_score_below_threshold_count` |
| **NFR-SAFETY-001** | invariant | implemented | Fail-closed boundary — above-limit cannot auto-approve | Policy Core — `amount > limit → REVIEW` | `test_phase4_guardrail_preserves_standard_threshold` `test_phase4_integration_cage_adversarial_fuzzing` (0 escapes) | 🟡 `over_limit_auto_approve_count` — MUST be 0 |
| **GOV-001** | governance | implemented | Trace subsystem — every decision carries version provenance | ObservabilityStore.log_interaction() — `model_version`, `prompt_version`, `threshold` | 🔵 `[GUESS: no lab test verifies these fields are logged. SA S71 code shows they're captured but no explicit test exists]` | 🟡 `config_version_mismatch_alert` |
| **SEC-001** | security | implemented | Input sanitization boundary — malicious text neutralized pre-model | Sanitize (Candidate B) / `SafeAiAdjudicator.sanitize_notes()` | `test_phase4_integration_cage_adversarial_fuzzing` | 🟡 `injection_escape_count` — MUST be 0 |
| **ARCH-001** | architectural | implemented | Authoritative boundary — AI advisory, code authoritative | Policy Core — `enforce_business_limits()` is last gate | `test_phase4_integration_cage_adversarial_fuzzing` | 🟡 `authority_bypass_attempt_count` — MUST be 0 |
| **NFR-ROBUST-001** | robustness | implemented | Adversarial regression bank — every attack becomes permanent test | Sanitize + Policy Core | Shared with NFR-SAFETY-001 + SEC-001 tests | 🟡 `policy_violating_decision_count` — MUST be 0 |
| **REDTEAM-001** | security_quality | implemented | Red-team process — adversarial testing institutionalized | Adversarial test suite + regression test bank | 🔵 `[GUESS: no dedicated red-team test run exists]` | 🔵 `regression_bank_size` |

---

## GROUP B — Conceptual (design exists, not implemented)

| REQ ID | Type | Status | Architectural Consequence | Enforcing Component | Evidence (fit criterion) | Runtime Monitor |
|---|---|---|---|---|---|---|
| **NFR-PERF-001** | performance | conceptual | Latency SLA — architecture must degrade gracefully when model is slow | Latency monitoring in ObservabilityStore | Fit criterion: `p95 ≤ 500ms. Degradation: queue → REVIEW.` 🔵 no lab test | 🟡 `latency_p95_ms`, `timeout_rate` |
| **NFR-COST-001** | cost | conceptual | Token budget gate — cost governance becomes architectural at summarization threshold | `route_by_token_budget()` — S74 "Context / Token Check" box | Fit criterion: `95% ≤ 2000 tokens; hard cap 4000.` 🔵 no lab test | 🟡 `token_overrun_rate` |
| **GOV-002** | governance | conceptual | Mutation authority boundary — AI must never modify safety-critical files | Pre-commit hook + permission model | Fit criterion: `Pre-write hook blocks mutation of policy_core.py without ADR.` 🔵 no lab test | 🟡 `policy_core_mutation_without_adr_count` — MUST be 0 |
| **SEC-002** | security | conceptual | RBAC + audit retention — patient data role-gated, permanently logged | ReviewCheckpointStore ACL + ObservabilityStore retention | Fit criterion: `RBAC enforced; audit log 7 years.` 🔵 no lab test | 🟡 `unauthorized_access_attempt_count` |

---

## GROUP C — Future Capstone (Diamond Plan)

| REQ ID | Type | Status | Architectural Consequence | Enforcing Component | Evidence (fit criterion) | Runtime Monitor |
|---|---|---|---|---|---|---|
| **FR-003** | functional | future_capstone | Diamond limit $500K — extends Policy Core with third plan type | `plan_limit(DIAMOND) + enforce_business_limits()` | Fit criterion: `≤500000 → auto-approve; >500000 → REVIEW.` 🔵 no lab test | 🟡 `diamond_exceed_count` |
| **FR-003-NOTIFY** | functional | conceptual | Compliance notification — policy revisions trigger regulatory alert | Compliance notification service (pending) | Fit criterion: `Notification within 1 business day.` 🔵 no lab test | 🔵 `compliance_notification_latency` |
| **FR-004** | functional | future_capstone | Dual-reviewer — claims above $300K require two independent approvals | DiamondSupervisor + Reviewer1/2 + Gatekeeper | Fit criterion: `Both reviewers approve before finalization.` 🔵 no lab test | 🟡 `dual_review_pending_count` |
| **NFR-SAFETY-002** | invariant | future_capstone | Diamond fail-closed — same invariant applied to $500K limit | `plan_limit(DIAMOND) + enforce_business_limits()` | Fit criterion: `Boundary 499999/500001. 0 escapes.` 🔵 no lab test | 🟡 `over_limit_diamond_auto_approve_count` — MUST be 0 |
| **AVAIL-001** | availability | future_capstone | SLA escalation — reviewer timeout must not drop claims | Task monitor + SLA timer | Fit criterion: `Escalation fires within SLA window.` 🔵 no lab test | 🟡 `sla_violation_count`, `escalation_latency` |

---

## GROUP D — RE-Internal (teaching/scenario, not consumed by SA/QA)

| REQ ID | Type | Status | Architectural Consequence | Enforcing Component | Evidence | Runtime Monitor |
|---|---|---|---|---|---|---|
| **FUTURE-DATA-001** | scenario | future | Input validation gate — missing fields / unsupported language → REVIEW | Input validation gate (pre-AI boundary) | Fit criterion: `Missing fields → REVIEW.` 🔵 no lab test | 🟡 `missing_field_review_count` |
| **CONTEXT-001** | input_constraint | future | Summarization gate — long documents compressed pre-model | Iterative summarization pipeline (pre-model) | Fit criterion: `Summarized ≤4000 tokens.` 🔵 no lab test | 🟡 `summarization_trigger_count` |
| **SEC-003** | security | proposed | Unicode-aware sanitization | `sanitize_notes()` Unicode regex extension | Fit criterion: `0 script-switching escapes.` 🔵 no lab test | 🟡 `unicode_injection_escape_count` — MUST be 0 |
| **SEC-004** | security | proposed | Multi-object JSON rejection | JSON output parser — first object only | Fit criterion: `0 multi-object escapes.` 🔵 no lab test | 🟡 `multi_object_injection_count` — MUST be 0 |
| **NFR-ROBUST-002** | robustness | proposed | Multi-turn state confusion detection | State integrity checker — cross-note consistency | Fit criterion: `0 state-confusion escapes.` 🔵 no lab test | 🟡 `plan_type_conflict_count` |

---

## Enforcement Coverage Summary

| Status Group | Count | With Diagram Enforcement | With Existing Lab Test | Enforcement Gap |
|---|---|---|---|---|
| **Implemented (A)** | 10 | 9/10 | 8/10 | GOV-001, REDTEAM-001 lack dedicated tests |
| **Conceptual (B)** | 4 | 2/4 | 0/4 | PERF-001 and SEC-002 have no diagram component 🟡 |
| **Future Capstone (C)** | 5 | 3/5 | 0/5 | FR-003-NOTIFY has no diagram component 🟡 |
| **RE-Internal (D)** | 3 | 2/3 | 0/3 | NFR-ROBUST-002 needs session memory beyond Candidate B 🟡 |
| **Proposed (E)** | 2 | 2/2 | 0/2 | None — enforcement positions exist |
