# ADR-001: Adopt Guarded Hybrid Architecture

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Date** | 🔵 2026-07-07 |

---

## Driving Requirements

| REQ ID | Why This Decision Matters |
|---|---|
| REQ-VHIS-FR-001 | The system must approve within limit — who checks the limit? |
| REQ-VHIS-FR-002 | Over-limit must route to REVIEW — who triggers the fork? |
| REQ-VHIS-NFR-001 | No AI bypass of deterministic checks — where in the pipeline? |
| REQ-VHIS-NFR-SAFETY-001 | No above-limit auto-approval — who enforces zero tolerance? |
| REQ-VHIS-NFR-002 | Explanation quality must be independently verified — on what path? |

🟡 `[SA S63 lists FR-001, FR-002, NFR-001. SA M5.2b adds NFR-002. NFR-SAFETY-001 added because SA S68 tags it to the same enforcement as ARCH-001 and NFR-001]`

---

## Options Considered

### Candidate A: Raw Single-Agent

```mermaid
flowchart TB
    A1[Clinical Note] --> A2[Single AI Adjudicator]
    A2 --> A3[Final Decision]
    A2 --> A4[Explanation]
    A2 --> A5[Trace]
```

> One AI component receives the clinical note, interprets it, decides the final action, generates explanation and logs. No deterministic post-check.

| Risk | Detail |
|---|---|
| Authority collapse | AI suggestion = final decision — no code validates output |
| Malformed output | No JSON validation gate, no fail-closed path |
| Explanation tangle | Explanation shares output channel with decision |
| Review unspecified | No checkpoint, no escalation path |

*(SA S42: "easiest to build, hardest to trust")*

---

### Candidate B: Guarded Hybrid ← CHOSEN

```mermaid
flowchart TB
    B1[Clinical Note] --> B2[Sanitize]
    B2 --> B3[AI Interpret]
    B3 --> B4[Parse JSON]
    B4 --> B5[Policy Core]
    B5 -->|Safe| B6[Decision]
    B5 -->|Unsafe / Over-Limit / Invalid| B7[REVIEW]
```

> AI interprets and suggests; deterministic code validates structure, enforces plan-aware business limits, routes unsafe cases to REVIEW. Explanation on a separate, independently evaluated path.

| Gate | What It Catches |
|---|---|
| **Sanitize** | Injection patterns redacted before text reaches AI |
| **AI Interpret** | Model reads sanitized notes, returns structured JSON suggestion |
| **Parse JSON** | Clean and validate JSON — malformed output → REVIEW |
| **Policy Core** | Deterministic limit enforcement — unknown actions, over-limit amounts → REVIEW |

*(SA S43: "let AI interpret, but let deterministic code decide")*

---

### Candidate C: Orchestrated Review-Rich

```mermaid
flowchart TB
    C1[Supervisor]
    C1 --> C2[Interpreter]
    C1 --> C3[Policy Validator]
    C1 --> C4[Explainer]
    C1 --> C5[Eval]
    C1 --> C6[Review]
    C1 --> C7[Diagnostics]
```

> Supervisor coordinates 6 specialist workers. Multi-worker orchestration with per-worker state, checkpoint, and retry.

| Trade-off | Detail |
|---|---|
| Gains | Strong availability, state continuity, extensible specialist roles |
| Costs | High complexity, large verification burden, orchestration overhead |
| When justified | Review volume exceeds threshold; production deployment with async workflows |

*(SA S44: "more suitable for a future-state or production setting")*

---

## Chosen

**Candidate B: Guarded Hybrid**

> Preserves deterministic final authority while using AI for note interpretation. The cage (Sanitize → AI Interpret → Parse JSON → Policy Core) ensures every AI output passes through deterministic gates before any decision is finalized.

---

## Evaluation Against Criteria

*(Scores: verbatim SA S46. Rationale: 🟡 synthesized)*

| Criterion | A | B | C | Why B Wins |
|---|---|---|---|---|
| **Invariant protection** | Weak | **Strong** | Strong | Policy Core's deterministic gate prevents over-limit auto-approves. C adds orchestration overhead B doesn't need. |
| **Authority separation** | Weak | **Strong** | Strong | AI suggests; Policy Core decides. The boundary is a function call — auditable and testable. |
| **Explanation isolation** | Weak | **Strong** | Strong | Decision and Explanation are independent paths. Two separate method calls, never converging. |
| **Availability design** | Weak | Medium | Strong | B provides checkpoint for over-limit. C adds richer retry but current volume doesn't justify complexity. |
| **State / review continuity** | Weak | Medium | Strong | B provides checkpoint store for paused reviews. C adds per-worker isolation — future need. |
| **Implementation complexity** | Low | **Medium** | High | B adds one wrapper class and one pipeline stage. C requires 1 supervisor + 6 workers. |
| **Fit to current VHIS lab** | Poor | **Best fit** | Advanced | B directly maps to Phase 3→4→5 progression. C appropriate for capstone, over-engineered for baseline. |

---

## Consequences

| Easier | Harder |
|---|---|
| **Safety auditing** — every decision trace goes through `enforce_business_limits()` | **More implementation complexity** — additional wrapper and pipeline stage |
| **Deterministic testability** — guardrails testable offline without live API | **Explicit wrapper maintenance** — new plan types/limits/actions must update the wrapper |
| **Clear authority boundary** — reviewers verify AI was advisory by inspecting pipeline order | 🟡 **Pipeline overhead per claim** — 4 stages vs 1 (latency cost justified by safety; monitor via NFR-PERF-001) |

*(First 2 rows each: SA M5.2b. 🟡 Latency overhead row inferred)*

---

## Re-Open Triggers

| Trigger | Source |
|---|---|
| **`guardrail_bypass_count > 0`** — any instance of unsafe claim reaching APPROVE | *(SA S63: "unsafe approval incident")* |
| **`review_backlog_growth > threshold`** — REVIEW queue exceeds reviewer capacity | *(SA S63: "review backlog explosion")* |
| **Policy change** — new plan type, new limit, new action vocabulary | *(SA S63: "policy change")* |
| 🟡 **Model replacement** — switch underlying LLM; replay adversarial suite against new model | 🟡 `[SA S71 replay_decision() for drift detection implies model changes trigger re-evaluation]` |

---

## Rejected Alternative Consequences

| Candidate | Why Rejected |
|---|---|
| **A: Raw Single-Agent** | **Permanently rejected.** Authority collapse — AI suggestion becomes final decision. SA S73: Phase 3 demonstrates adversarial notes reach APPROVE. Malformed output handling is weak. |
| **C: Orchestrated Review-Rich** | **Deferred, not permanently.** Gains stronger availability and state continuity but pays with high complexity. Reconsider when: review volume exceeds threshold, Diamond Plan deployed, or production SLAs required. |

*(A: SA M5.2b. C: 🟡 "deferred" — SA S44 says "more suitable for future-state")*

---

## Re-Opening Conditions

🟡 `[SA S63 lists triggers; process from QA M4 maintenance ADR template]`

| Condition | Process |
|---|---|
| A re-open trigger fires | File maintenance ADR (ADR-003) within one sprint, evaluating whether ADR-001 remains valid |
| Review backlog exceeds threshold 2 consecutive sprints | Initiate architecture exploration loop with Candidate C as starting candidate |
| Model is replaced | Replay full adversarial suite. If escape count > 0, escalate to architecture review before deployment |
| New plan type added | Update driven_by list, re-validate all 7 evaluation criteria, verify Policy Core enforces with same fail-closed pattern |
