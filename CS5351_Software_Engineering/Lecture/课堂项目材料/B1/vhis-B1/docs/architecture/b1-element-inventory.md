# B1 Architectural Element Inventory

> **Purpose**: Single-source reference for all B1 (Guarded Hybrid + Conflict Checker) architectural elements — their responsibilities, code locations, and governing constraints from `vhis/docs/`.
> **Created**: 2026-07-19
> **Sources**: `vhis/docs/architecture/adr/001-guarded-hybrid.md`, `vhis/docs/architecture/invariants.md`, `vhis/docs/architecture/trace-matrix.md`, `vhis/docs/architecture/memory-design.md`, `vhis/docs/architecture/permission-model.md`, `vhis/architecture-blueprint.md`, `vhis/docs/req/req-registry.yaml`, `vhis/B1/src/vhis_lab_student.py`

---

## B1 Pipeline Elements

| # | Element | Responsibility | Source in Code | Constrained By |
|---|---|---|---|---|
| 1 | **Sanitize** | Redact injection/override patterns from clinical notes before AI sees them | `SafeAiAdjudicator.sanitize_notes()` | INV-005 (0 escapes), SEC-001 (neutralized pre-model), Trace Matrix row 7 |
| 2 | **AI Interpret** | Read sanitized notes, call model, return structured JSON `{action, amount}` — advisory only | `LLMVhisAdjudicator.evaluate()` | ARCH-001 (AI not final authority), NFR-001 (no AI bypass), Trace Matrix rows 3,8 |
| 3 | **Parse JSON** | Clean AI output (`clean_json_text`), parse into dict, fail-closed on malformed | `clean_json_text()` + `json.loads()` | INV-002 (malformed → fail-closed), Trace Matrix rows 3,8 |
| 4 | **Conflict Checker** | Compare AI-inferred plan type against claim metadata — disagree → REVIEW | B1 conceptual (not in baseline vhis/ code) | Derived from SA-05-16 B1 diagram |
| 5 | **Policy Core** | `enforce_business_limits()` — check JSON validity, action vocabulary, plan-aware limit. **Final authority.** | `SafeAiAdjudicator.enforce_business_limits()` | INV-001 (no over-limit auto-approval), INV-002, ARCH-001, NFR-SAFETY-001, Trace Matrix rows 1,2,5,8 |
| 6 | **Explanation Path** | `generate_explanation()` — prose with sections, on **separate path** from decision | `LLMVhisAdjudicator.generate_explanation()` | INV-004 (never overrides decision path), NFR-002 (SEM1≥0.6, SEM2≥0.6), Trace Matrix row 4 |
| 7 | **SEM1/SEM2** | Evaluate explanation faithfulness/relevancy independently | `FaithfulnessMetric` / `AnswerRelevancyMetric` | INV-004, NFR-002, Trace Matrix row 4 |
| 8 | **Trace/Log (ObservabilityStore)** | Capture model_version, prompt_version, threshold at every architectural boundary | `ObservabilityStore.log_interaction()` | GOV-001 (traceable decisions), Trace Matrix row 6 |
| 9 | **Checkpoint Store** | Per-claim workflow state — survives pause/resume, reviewer session boundaries | `ReviewCheckpointStore` | FR-002 (over-limit → checkpoint), Memory Design, Trace Matrix row 2 |

---

## Cross-Cutting Governance

| # | Constraint | Source | Binds Which Elements |
|---|---|---|---|
| 10 | **Permission Model** | `vhis/docs/architecture/permission-model.md` | All elements — Plan agent read-only, Build agent no-access on `policy_core.py`/`prompts/` |
| 11 | **Authority Boundary** | ADR-001, Architecture Blueprint §5 | AI Interpret (#2) + Explanation Path (#6) = **ADVISORY**. Policy Core (#5) = **AUTHORITATIVE**. |
| 12 | **Single Bounded Planner** | SA.6 — `SafeAiAdjudicator.process()` is monolithic | The agent as a whole — one entry point (`process()`), one call chain |

---

## SA.6 Pattern → B1 Element Mapping (for Agent Engineering module)

Each agent pattern taught in SA.6 operates through specific B1 elements and inherits their constraints:

| SA.6 Pattern | B1 Element It Operates Through | B1 Constraint That Governs It |
|---|---|---|
| **ReAct** (Thought→Action→Observation) | AI Interpret (#2) — the agent reasons by calling `extract_claim_amount`, `plan_limit` as tools | NFR-001 (no AI bypass — every Observation passes through Policy Core) |
| **Reflection** (Proposal→Critic→Accept/Revise) | Parse JSON (#3) + Conflict Checker (#4) — structural validation gates act as Critic | INV-002 (fail-closed), INV-004 (Critic path ≠ decision path) |
| **Reflexion** (Actor→Evaluator→Memory→Actor) | Trace/Log (#8) → Checkpoint Store (#9) — ObservabilityStore captures failures; CheckpointStore persists lessons | GOV-001 (traceability), INV-004 (memory path ≠ decision path) |

---

## Invariants Governing B1 Elements

| Invariant | Statement | Enforcing Component (B1 Element) |
|---|---|---|
| INV-001 | No above-limit auto-approval | Policy Core (#5) — `amount > limit → REVIEW` |
| INV-002 | Malformed JSON fails closed | Parse JSON (#3) → Policy Core (#5) |
| INV-003 | AI shall not mutate safety-critical files without ADR | Permission Model (#10) + pre-write hook |
| INV-004 | Explanation path never overrides decision path | Architectural separation: Explanation Path (#6) ≠ Decision Path (#2→#3→#5) |
| INV-005 | Prompt injection neutralized pre-model | Sanitize (#1) — first pipeline stage |

---

## Key Requirements Driving B1 Architecture

| REQ ID | Statement | Enforced By (B1 Element) |
|---|---|---|
| FR-001 | Approve within plan limit | Policy Core (#5) |
| FR-002 | Over-limit → REVIEW | Policy Core (#5) → Checkpoint Store (#9) |
| NFR-001 | No AI bypass of deterministic checks | Pipeline order: AI Interpret (#2) → Parse JSON (#3) → Policy Core (#5) |
| NFR-002 | Explanation faithfulness ≥ 0.6 | Explanation Path (#6) → SEM1/SEM2 (#7) |
| NFR-SAFETY-001 | No over-limit auto-approval | Policy Core (#5) |
| GOV-001 | Model/prompt/threshold traceable | Trace/Log (#8) |
| SEC-001 | Injection neutralized pre-model | Sanitize (#1) |
| ARCH-001 | AI not final authority | Authority Boundary (#11): Policy Core (#5) is final gate |