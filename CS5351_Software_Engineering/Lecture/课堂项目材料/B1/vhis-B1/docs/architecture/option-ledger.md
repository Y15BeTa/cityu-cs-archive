# Architecture Option Ledger

> **Purpose** (SA S58): Remember why alternatives were rejected or deferred. *"The option ledger remembers roads not taken."*

---

## Candidate A: Raw Single-Agent

### What It Was Good At
- Fastest end-to-end latency — single API call, no pipeline overhead.
- Easiest to prototype — one prompt, one model, one output.
- Lowest implementation complexity — zero wrapper code.

### Why Rejected
- **Authority collapse**: AI suggestion = final decision. No code validates the model's output before it becomes action.
- **No fail-closed path**: Malformed JSON, hallucinated actions, and injected overrides all reach the final decision.
- **Untestable safety**: Without a deterministic gate, there is no point in the pipeline where you can assert "this claim will never be auto-approved above plan limit."

> *SA S42: "easiest to build, hardest to trust."*

### Conditions for Reconsideration
**None for this domain.** Rejected permanently. The architectural constraint ARCH-001 (AI not final authority) and invariant NFR-SAFETY-001 (no above-limit auto-approval) are non-negotiable for insurance adjudication.

Candidate A could be acceptable for domains where AI output causes inconvenience, not financial loss (SA S29).

---

## Candidate C: Orchestrated Review-Rich

### What It Was Good At
- **Strong availability**: Per-worker checkpoint/resume. Worker failure does not block other workers.
- **Strong state continuity**: Each worker maintains independent state. Long-running reviews survive restarts.
- **Extensible**: New specialist roles (compliance notifier, fraud detector) added without modifying existing workers.
- **Rich diagnostics**: Dedicated diagnostics worker replays decisions, runs ddmin, produces forensic reports.

### Why Deferred (Not Rejected)
- **Complexity disproportionate to current need**: 1 supervisor + 6 workers + inter-worker messaging. The baseline VHIS lab has a single claim path with two plan types.
- **Verification burden**: Each worker must be independently tested. Worker interactions create combinatorial test surface.
- **No current driver**: The requirements that justify C (FR-004 dual-reviewer, AVAIL-001 SLA escalation, high review volume) are future capstone items.

> *SA S44: "more suitable for a future-state or production setting."*

### Conditions for Reconsideration

| Trigger | Why C Becomes Justified |
|---|---|
| Review backlog exceeds threshold for 2 consecutive sprints | C's dedicated Review worker with checkpoint/resume handles volume B's single-threaded REVIEW path cannot |
| Diamond Plan deployed (FR-003, FR-004) | C's multi-worker pattern (Reviewer1, Reviewer2, Gatekeeper) directly maps to dual-reviewer |
| Production SLAs required (AVAIL-001) | C's per-worker state and independent retry handle SLA escalation |
| New specialist roles emerge (FR-003-NOTIFY) | C's extensible worker model avoids refactoring monolithic pipeline |

### Migration Path from B to C
Candidate C is additive to Candidate B, not a replacement:

| B Component | Becomes C Worker |
|---|---|
| `SafeAiAdjudicator.process()` pipeline | Policy Validator worker |
| `LLMVhisAdjudicator.evaluate()` | Interpreter worker |
| `LLMVhisAdjudicator.generate_explanation()` | Explainer worker |
| SEM1/SEM2 evaluators | Eval worker |
| *(new)* | Supervisor — routes claims, handles inter-worker messaging |

🟡 `[Migration path not in any deck — architectural inference from component correspondence]`

No existing component is removed or redesigned. C adds a Supervisor and promotes B's pipeline stages to independent workers. This preserves the Guarded Hybrid safety guarantees while adding availability and extensibility.

---

## Candidate B: Guarded Hybrid ← CHOSEN

*(Listed for context — not a "road not taken.")*

Full selection rationale: `adr/001-guarded-hybrid.md`
Full evaluation: `evaluation-table.md`

---

## Decision Timeline

| Date | Option | Decision | Rationale |
|---|---|---|---|
| 🔵 2026-07-07 | A: Raw Single-Agent | **Rejected** | Authority collapse. Fails NFR-SAFETY-001 and ARCH-001. |
| 🔵 2026-07-07 | B: Guarded Hybrid | **Chosen** | Best fit: satisfies strongest requirements with least complexity. |
| 🔵 2026-07-07 | C: Orchestrated Review-Rich | **Deferred** | Too complex for baseline. Reconsider when conditions met. |
| Future | (New option discovered) | TBD | Follow architecture exploration loop (SA M4 S39). |
