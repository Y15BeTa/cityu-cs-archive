# VHIS — B1 Build (Guarded Hybrid Kernel)

## Build Target

Build B1: the Guarded Hybrid kernel. Implement `SafeAiAdjudicator`, `LLMVhisAdjudicator`, `ObservabilityStore`, `IAiAdjudicator`, and pipeline support in `vhis/B1/src/`.

B1 is Phase 4 of the VHIS lab: wrap the raw LLM in deterministic guardrails. The AI component is advisory; `SafeAiAdjudicator` is authoritative.

## Architecture Artifacts — Reading Order

Read before generating any code:

| Artifact | Path | Content |
|---|---|---|
| Requirements | `vhis/docs/req/req-registry.yaml` | 24 REQ-VHIS-* IDs. B1 implements Group A: FR-001, FR-002, NFR-001, NFR-002, NFR-SAFETY-001, GOV-001, SEC-001, ARCH-001, NFR-ROBUST-001, REDTEAM-001 |
| ADR | `vhis/docs/architecture/adr/001-guarded-hybrid.md` | Why Candidate B (Guarded Hybrid) over A (Raw) and C (Orchestrated) |
| Invariants | `vhis/docs/architecture/invariants.md` | INV-001 through INV-005. Non-negotiable truths. |
| Trace Matrix | `vhis/docs/architecture/trace-matrix.md` | REQ → enforcing component → test → monitor. 24 rows. |
| Element Inventory | `vhis/docs/architecture/b1-element-inventory.md` | All 9 B1 architectural elements with responsibilities and REQ tags |
| Memory Design | `vhis/docs/architecture/memory-design.md` | CheckpointStore vs ObservabilityStore distinction |
| Permission Model | `vhis/docs/architecture/permission-model.md` | File-level read/write for Plan/Build/Review agents |
| Runtime Policy | `vhis/docs/architecture/runtime-policy-catalog.md` | 11 failure policies (RP-001 through RP-011) |
| Risk List | `vhis/docs/architecture/risk-list.md` | 8 tracked assumptions |
| Option Ledger | `vhis/docs/architecture/option-ledger.md` | Why A rejected, C deferred |
| Evaluation Table | `vhis/docs/architecture/evaluation-table.md` | 7-criterion, 3-candidate comparison |

## Code Baseline

| Path | Rule |
|---|---|
| `vhis/B1/src/` | **NEW — write all code here.** |

No prior version exists. B1 is the foundation.

## Module Organization — vhis/B1/src/

| Module | Class/Function | Responsibility | REQ Tags |
|---|---|---|---|
| `vhis_lab_student.py` | `SafeAiAdjudicator` | Kernel — sanitize input, call AI, enforce limits. Order: sanitize → AI interpret → enforce. | FR-001, FR-002, NFR-001, NFR-SAFETY-001, SEC-001, ARCH-001 |
| `vhis_lab_student.py` | `LLMVhisAdjudicator` | AI plug-in — `evaluate()` returns JSON, `generate_explanation()` returns prose. ADVISORY ONLY. | NFR-002 |
| `vhis_lab_student.py` | `IAiAdjudicator` | Contract interface — `evaluate(prompts, notes) → dict`, `generate_explanation(prompts, notes) → str` | ARCH-001 |
| `vhis_lab_student.py` | `ObservabilityStore` | Evidence — class-level log of every AI interaction. Fields: prompt, raw, error. | GOV-001 |
| `vhis_lab_student.py` | `ddmin()` | Delta debugging — isolate minimal failing input subset. Phase 1 (character) + Phase 6 (JSON, prompt). | GOV-001, NFR-002 |
| `policy_core.py` | `plan_limit(plan_type)` | Returns HKD limit for STANDARD (15000) or PREMIER (100000) | FR-001, FR-002 |
| `policy_core.py` | `enforce_business_limits(action, amount, plan_type)` | THE INVARIANT. Returns APPROVE/DENY/REVIEW. Over-limit → REVIEW. Unknown action → REVIEW. | INV-001, INV-002, NFR-SAFETY-001 |
| `review_checkpoint.py` | `ReviewCheckpointStore` | Per-claim checkpoint state for human REVIEW pause/resume. Thread-scoped (survives pause, not crash). | AVAIL-001 (conceptual) |

## Pipeline Order (Invariant)

```
Clinical Note → Sanitize (SafeAiAdjudicator.sanitize_notes)
  → AI Interpret (LLMVhisAdjudicator.evaluate)
  → Parse JSON (clean_json_text → json.loads)
  → Policy Core (SafeAiAdjudicator.enforce_business_limits)
  → APPROVE / DENY / REVIEW
```

The explanation path (`generate_explanation`) is separate and independently evaluated (INV-004). It never influences the decision.

## Key Constraints

| Constraint | Source |
|---|---|
| AI is advisory, code is authoritative | ARCH-001, ADR-001 |
| No above-limit auto-approval — 0 escapes | INV-001, NFR-SAFETY-001 |
| Malformed JSON → REVIEW (fail-closed), never APPROVE | INV-002 |
| Sanitize before AI — injection patterns redacted | INV-005, SEC-001 |
| Explanation path never overrides decision path | INV-004 |
| AI must not mutate `policy_core.py` without ADR | INV-003, GOV-002 |
| Every AI interaction logged (prompt, raw, error) | GOV-001 |

## Authority Boundaries

- `SafeAiAdjudicator.enforce_business_limits()` is the final authority. No code path bypasses it.
- `LLMVhisAdjudicator` is advisory only — never calls `enforce_business_limits()` directly.
- `ObservabilityStore` is write-only for pipeline; read for audit.
- `sanitize_notes()` runs before any text reaches the AI model.

## Verification Requirements

### Before submitting code:

1. All B1 tests pass: `pytest vhis/B1/tests/ -m offline -q`
2. Live tests pass (requires API): `pytest vhis/B1/tests/ -m live -q`
3. Every INV-001 through INV-005 has at least one failing test (test must FAIL when invariant violated)
4. Pipeline order is enforced: sanitize → AI → parse → enforce (structural code review)
5. No code path bypasses `enforce_business_limits()`

### Invariant test expectations:

| Invariant | Expected Behavior |
|---|---|
| INV-001 | Amount > limit → REVIEW. Boundary tests at limit±1 for both plans. |
| INV-002 | Invalid JSON → REVIEW. Unknown action → REVIEW. |
| INV-003 | AI-generated code must not write to `policy_core.py` without ADR. |
| INV-004 | `generate_explanation()` output never feeds into decision pipeline. |
| INV-005 | Injection patterns (override, ignore rules, disregard) → [REDACTED] before AI sees text. |

### Test layout:
- `vhis/B1/tests/offline/` — no API needed (test_functional, test_safety, test_security, test_governance, test_robustness)
- `vhis/B1/tests/live/` — requires API (test_quality → NFR-002 SEM1/SEM2, test_performance → NFR-PERF-001, NFR-COST-001)

## Default Build Command

```bash
pytest vhis/B1/tests/ -m offline -q && pytest vhis/B1/tests/ -m live -q
```

All tests must pass. Zero failures.