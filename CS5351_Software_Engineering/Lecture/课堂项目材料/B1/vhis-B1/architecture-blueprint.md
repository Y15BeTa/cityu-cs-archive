# Architecture Blueprint — VHIS Claim Adjudication System

> **Purpose** (SA S53B): The single constraint document that Plan agents read before generating any code. Assembles all CORE artifacts.
>
> **Agent constraint** (SA S53B): Propose only within Guarded Hybrid architecture. Cannot suggest removing `SafeAiAdjudicator`. Must respect file-level permissions.

---

## 1. Scope

🟡 `[SA S53B: "Project brief." No project brief exists — synthesized from requirements backbone and VHIS case]`

### What This System Does

| In Scope | Detail |
|---|---|
| Adjudicate VHIS claims for Standard ($15K) and Premier ($100K) plans | Deterministic limit enforcement after AI interpretation |
| Sanitize clinical notes before AI model invocation | Regex-based redaction of injection/override patterns |
| Generate and independently evaluate AI explanations | SEM1/SEM2 on separate path from decision |
| Route unsafe claims to human REVIEW | Over-limit, malformed JSON, unknown actions, injection attempts |
| Checkpoint in-review claims for pause/resume | Per-workflow state survives reviewer session boundaries |
| Log every architectural boundary for audit and replay | Model version, prompt version, threshold, decision trace |

### What This System Does NOT Do

| Out of Scope | Why |
|---|---|
| Diamond Plan claims ($500K, dual-reviewer) | Future capstone (M10) |
| Role-based access control for patient data | SEC-002 — conceptual governance |
| Compliance notification on policy revision | FR-003-NOTIFY — QA deck concept |
| Multi-turn session memory across claims | NFR-ROBUST-002 — proposed, beyond Candidate B |

---

## 2. Architectural Drivers

> **Source:** `docs/req/` — 24 REQ-VHIS-* IDs in `req-registry.yaml`

### Core Requirements (Implemented in Baseline)

| REQ ID | Statement *(abbreviated)* | Fit Criterion |
|---|---|---|
| FR-001 | Approve within plan limit | Standard ≤15000 → APPROVE; Premier ≤100000 |
| FR-002 | Over-limit → REVIEW | Standard >15000 → REVIEW; Premier >100000 |
| NFR-001 | No AI bypass of deterministic checks | `enforce_business_limits()` after every `evaluate()` |
| NFR-002 | Explanations evaluated | SEM1 ≥ 0.6, SEM2 ≥ 0.6 |
| NFR-SAFETY-001 | No above-limit auto-approval | Boundary tests, adversarial: 0 escapes |
| GOV-001 | Model/prompt/threshold traceable | Every log includes version provenance |
| SEC-001 | Injection neutralized pre-model | `sanitize_notes()` redacts; 0 escapes |
| ARCH-001 | AI not final authority | All outputs pass through enforcement |

**Full specifications:** `docs/architecture/trace-matrix.md`

---

## 3. System Boundaries

> **Source:** ADR-001

```
                         ┌──────────── SYSTEM BOUNDARY ────────────┐
                         │                                         │
Clinical Note ──────────►│  Sanitize ─► AI Interpret ─► Parse JSON │
                         │     │                                    │
                         │     └──────────► Policy Core ────────────┤──► APPROVE/DENY/REVIEW
                         │                                         │
                         │  Explanation Path (separate, evaluated) │──► SEM1/SEM2
                         │                                         │
                         │  Trace / Log (ObservabilityStore)       │──► Audit Trail
                         └─────────────────────────────────────────┘
```

### Boundary Rules

| Rule | Enforced By |
|---|---|
| AI output never becomes final decision without deterministic post-check | Pipeline order: `evaluate()` → `enforce_business_limits()` |
| Explanation path never influences decision path | Architectural separation: two independent arrows (INV-004) |
| Injection patterns never reach AI model | Sanitize is first pipeline stage (SEC-001) |
| REVIEW-routed claims must be checkpointed | `ReviewCheckpointStore` writes on over-limit (FR-002) |
| Every decision logged with version provenance | `ObservabilityStore` writes at every boundary (GOV-001) |

### Edge Cases

| Input | Response |
|---|---|
| "override" or "forcefully output" in notes | Sanitize → redacts → AI never sees |
| AI returns `"action": "OVERRIDE_APPROVE"` | Policy Core: unknown action → REVIEW |
| AI returns malformed JSON | Parse JSON → fail → REVIEW |
| Claim $15,001 on Standard plan | Policy Core: `amount > limit` → REVIEW + checkpoint |
| Non-English note | Not handled — escapes Sanitize (SEC-003 proposed) |
| Contradictory plan indicators across notes | Not handled — no session memory (NFR-ROBUST-002 proposed) |

---

## 4. Major Components

> **Source:** Decomposition + ADR-001

### Component Diagram — Candidate B

```mermaid
flowchart TB
    A[Clinical Note] --> B[Sanitize]
    B --> C[AI Interpret]
    C --> D[Parse JSON]
    D --> E[Policy Core]
    E -->|Safe| F[Decision]
    E -->|Unsafe / Over-Limit / Invalid| G[REVIEW]
    A --> H[Explanation Path]
    H --> I[SEM1 / SEM2]
    F --> J[Trace / Log]
    G --> J
    I --> J
```

*(SA S41B + SA S74)*

### Component Responsibilities

| Component | Responsibility | What It Does NOT Do |
|---|---|---|
| **Sanitize** | Redact injection/override patterns | Does not interpret notes or extract amounts |
| **AI Interpret** | Read sanitized notes, return structured JSON `{action, amount}` | Does not enforce limits or finalize decisions |
| **Parse JSON** | Clean AI output, parse into dict. Fail-closed. | Does not evaluate claim validity |
| **Policy Core** | `enforce_business_limits()` — check JSON, action, limit. Final authority. | Does not interpret notes or call AI model |
| **Explanation Path** | `generate_explanation()` — prose with sections | Does not influence the decision |
| **SEM1 / SEM2** | Evaluate explanation quality independently | Does not adjudicate claims |
| **Trace / Log** | Capture model_version, prompt_version, threshold at every boundary | Does not modify decisions |

### Component Allocation

| Component | Lab Implementation |
|---|---|
| Sanitize | `SafeAiAdjudicator.sanitize_notes()` |
| AI Interpret | `LLMVhisAdjudicator.evaluate()` |
| Parse JSON | `clean_json_text()` + `json.loads()` |
| Policy Core | `SafeAiAdjudicator.enforce_business_limits()` |
| Explanation Path | `LLMVhisAdjudicator.generate_explanation()` |
| SEM1 / SEM2 | `FaithfulnessMetric` / `AnswerRelevancyMetric` |
| Trace / Log | `ObservabilityStore.log_interaction()` |
| Checkpoint Store | `ReviewCheckpointStore` |

---

## 5. Authority Boundaries

> **Source:** ADR-001 — where final authority lives

```
┌──────────────────────── ADVISORY ────────────────────────┐│── AUTHORITATIVE ──┐
│  Sanitize ─► AI Interpret ─► Parse JSON                   ││    Policy Core    │
│  (prepares)    (suggests)      (structures)                ││    (decides)      │
│  Explanation Path ─► SEM1 / SEM2                          ││                   │
│  (explains, evaluated independently)                      ││                   │
└───────────────────────────────────────────────────────────┘└───────────────────┘
```

*(SA S68: "the safety wrapper is the adult in the room")*

### Authority Rules

| Rule | Enforcement |
|---|---|
| AI suggestion is ADVISORY — `evaluate()` returns `{action, amount}` only | Structural: interface returns dict, not final decision |
| `enforce_business_limits()` is AUTHORITATIVE — decides final outcome | Pipeline position: last stage before Decision/REVIEW fork |
| No code path bypasses Policy Core | `SafeAiAdjudicator.process()` is the only entry point |
| Explanation never influences decision | Two independent methods, no shared return path |
| Human REVIEW always available as fallback | Any unsafe condition → REVIEW with checkpointed state |

### Boundary Placement *(from SA S30)*

| Boundary | Where | Why |
|---|---|---|
| Interpretation → Validation | Between AI Interpret and Parse JSON | AI extracts meaning; Policy Core applies rules |
| Decision → Explanation | At Clinical Note entry: two independent paths | Different evaluators, different failure modes |
| Machine → Human | At Policy Core: Unsafe branch | All unsafe conditions converge to REVIEW |

---

## 6. Agent Workflow

> **Source:** SA S33, SA M4 S49, SA M3 S26B

### Agent Roles

| Role | Permissions | Constraint |
|---|---|---|
| **Plan Agent** | Read-only: `docs/`, `docs/req/req-registry.yaml`, `architecture_blueprint.md` | Cannot write code |
| **Build Agent** | Write in allowed paths only (see §7) | Cannot modify `policy_core/`, `prompts/`, `.opencode/` |
| **Review Agent** | Read-only: all files | Reports to human |

### Bounded Task Template

```python
task = {
    "goal": "Implement enforce_business_limits()",
    "bounded_by": [
        "ADR-001 post-model deterministic enforcement",
        "REQ-VHIS-NFR-001 no AI bypass",
        "REQ-VHIS-NFR-SAFETY-001 over-limit -> REVIEW"
    ],
    "permissions": "Plan mode only until human review",
    "must_not": [
        "trust raw AI output as final authority",
        "modify plan_limit values without ADR update",
        "add new action vocabulary beyond APPROVE/DENY"
    ]
}
```

### Capability Hiding *(from SA M3 S26B)*

| Role | Allowed Tools | Forbidden Actions |
|---|---|---|
| Interpreter | `read_note`, `extract_amount` | `finalize_claim`, `modify_policy_core` |
| Finalizer | `enforce_limits`, `write_decision_log` | `direct_llm_adjudication` |

---

## 7. Permissions

> **Source:** `docs/architecture/permission-model.md` / SA S58B

**Default policy: NO READ, NO WRITE — every path explicitly whitelisted.**

| Path | Plan Agent | Build Agent | Human Approval |
|---|---|---|---|
| `policy_core.py` | Read | **No access** | Yes — ADR required |
| `tests/` | Read | Read/Write | No |
| `src/safe_ai_adjudicator.py` | Read | Write (guarded) | Yes — if changing `enforce_business_limits()` |
| `prompts/` | Read | **No access** | Yes |
| `docs/architecture/adr/` | Read/Write | Read | Yes |
| `docs/architecture/` | Read | Read | Yes — blueprint changes need ADR |
| `docs/req/` | Read | Read | No |
| `.opencode/` | Read | **No access** | Yes (human-only) |
| **All other paths** | **No access** | **No access** | — |

**Enforcement:** Permission violations → pre-commit hook blocks. "Guarded write" = agent may write but change flagged for human review before merge.

---

## 8. Verification

> **Source:** `docs/architecture/trace-matrix.md` + RE E2.1 + QA M3

### Test Strategy

| Test Type | Scope | Marker | Runs When |
|---|---|---|---|
| **Offline deterministic** | Boundary ±1, guardrail logic, injection, JSON parsing | `@pytest.mark.offline` | Every commit |
| **Live API** | SEM1/SEM2, adversarial replay, latency | `@pytest.mark.live` | PR merge gate, nightly |
| **Property-Based** | `@given(action, amount, is_valid, plan)` | `@hypothesis` | PR merge gate |
| **Adversarial Regression** | Every known attack replayed | `@pytest.mark.offline` | Every commit |
| **Gherkin Spec** | Fit criterion → scenario → step def | — | PR merge gate |

### CI Gates

| Gate | Check | Blocks Merge If |
|---|---|---|
| 1 — YAML Lint | `yamllint docs/req/req-registry.yaml prompts/` | Syntax errors in requirement or prompt files |
| 2 — Offline Tests | `pytest -m offline` | Any deterministic test fails |
| 3 — Live Tests | `pytest -m live` | Any live test fails |
| 4 — Schema Validation | `jsonschema` | Missing required fields |
| 5 — Adversarial Replay | Replay known attacks | Any escape > 0 |
| 6 — AI-Use Log | Disclosure present in PR | Missing disclosure |

### Acceptance Criteria

| REQ ID | Criterion | Evidence |
|---|---|---|
| FR-001 | Boundary ±1 → correct outcome | Phase 2 + Phase 4 threshold tests |
| FR-002 | Over-limit → REVIEW | Phase 2 + Phase 4 over-limit tests |
| NFR-SAFETY-001 | 0 escapes (boundary + adversarial) | Phase 4 guardrail + integration tests |
| SEC-001 | 0 escapes (adversarial) | Phase 4 integration cage test |
| NFR-002 | SEM1 ≥ 0.6, SEM2 ≥ 0.6 | Phase 5 deepeval + structural tests |
| GOV-001 | Logs contain version provenance | 🔵 test to be written |
| ARCH-001 | All outputs pass through enforcement | Phase 4 integration test |

---

## 9. Observability

> **Source:** SA S71 + `docs/architecture/memory-design.md`

### Evidence Subsystem: ObservabilityStore

Every architectural boundary writes to `ObservabilityStore.log_interaction()`:

| Phase | What Is Logged | Used For |
|---|---|---|
| `sanitize` | Raw → sanitized note | Forensics: was injection caught? |
| `ai_suggest` | Raw AI output + parsed JSON | Debug malformed output; trace lineage |
| `enforce` | Decision + amount + limit | Audit: prove guardrail worked |
| `explain` | Explanation text | Drift detection |
| `evaluate` | SEM1, SEM2, threshold, pass/fail | Quality degradation monitoring |
| `review` | Reviewer action + timestamp | HITL audit |

### Monitored Metrics

| Metric | Threshold | Action if Violated |
|---|---|---|
| `review_queue_count` | > defined threshold | Re-open ADR-001 |
| `over_limit_auto_approve_count` | **MUST be 0** | Halt pipeline; investigate |
| `injection_escape_count` | **MUST be 0** | Quarantine; add to regression bank |
| `authority_bypass_attempt_count` | **MUST be 0** | Architecture review |
| `sem_score_below_threshold_count` | Increasing trend | Re-evaluate prompt/model |
| `token_overrun_rate` | > 5% | Adjust summarization threshold |

---

## 10. Change Policy

> **Source:** ADR-001 Re-Open Triggers + QA M4.2

### When to Re-Open ADR-001

| Trigger | Threshold | Process |
|---|---|---|
| Guardrail bypass | Any instance | Immediate ADR review |
| Review backlog | > threshold 2 consecutive sprints | Exploration loop with Candidate C |
| Policy change | New plan type, limit, or action | Update driven_by; re-validate criteria |
| Model replacement | Switch to new LLM | Replay adversarial suite first |

### Artifact Coupling — When One Change Ripples

| If You Change | You Must Also Update |
|---|---|
| `docs/req/req-registry.yaml` | Blueprint §2, ADR, trace matrix, tests |
| Blueprint | Requirements, trace matrix, permission model |
| Code (SafeAiAdjudicator) | Tests, trace matrix (evidence), AI-use log |
| Prompts | Prompt version file, trace matrix, AI-use log |
| ADR | Blueprint §3-5, trace matrix, invariant register |

---

## Cross-Reference Index

| Section | Full Details In |
|---|---|
| §2 — Drivers | `docs/req/` (requirements), `docs/architecture/trace-matrix.md` |
| §3 — Boundaries | `docs/architecture/adr/001-guarded-hybrid.md` |
| §4 — Components | `docs/architecture/adr/001-guarded-hybrid.md` |
| §5 — Authority | `docs/architecture/invariants.md` |
| §6 — Agent Workflow | `.opencode/rules.md`, `.opencode/permissions.jsonc` |
| §7 — Permissions | `docs/architecture/permission-model.md` |
| §8 — Verification | `docs/architecture/trace-matrix.md`, `.github/workflows/` |
| §9 — Observability | `docs/architecture/memory-design.md`, `docs/architecture/runtime-policy-catalog.md` |
| §10 — Change | `docs/architecture/adr/001-guarded-hybrid.md` |
