# VHIS — B3.1 Revision Build (Explanation Faithfulness)

## Build Target

B3.1 is a **revision build** triggered by test evidence: `test_NFR_002_explanation_quality_sem` — faithfulness score 0.57, below 0.60 threshold. The coding agent followed ADR-005 exactly; all 93 structural tests pass. The failure is an architecture gap, not a code bug.

B3.1 applies five ADD-R transformations (T1–T5) to the B3 architecture. New code goes in `vhis/B3.1/src/` only. B1 is IMMUTABLE. B3 is FROZEN.

## Architecture Artifacts — Reading Order

Read in order before generating any code. B3.1 depends on all prior layers.

### B1 + B2 + B3 Artifacts (prerequisite — IMMUTABLE or FROZEN)

| Layer | Directory | Key Artifacts |
|---|---|---|
| B1 (IMMUTABLE) | `vhis/docs/` | ADR-001, INV-001..INV-005, trace matrix, permission model, element inventory |
| B2 (FROZEN, in B3/src/) | `vhis/docs2/` | ADR-004, INV-006..INV-007, architecture blueprint |
| B3 (FROZEN) | `vhis/docs3/` | ADR-005, INV-008..INV-011, MCP manifest, structural constraints, verification constraints |

### B3.1 Artifacts (this build — read ALL before coding)

| Artifact | Path | Content |
|---|---|---|
| ADR-005 Revision | `vhis/docs4/architecture/adr/005-revision-b3.1.md` | Gap drivers, 5 transformations, new guarantees, re-open triggers |
| Delta Specification | `vhis/docs4/architecture/delta-specification.md` | **OBSOLETED / ADDED / MODIFIED / FROZEN** — the coding agent handoff. Read this first. |
| Updated Trace Matrix | `vhis/docs4/architecture/trace-matrix-b3.1.md` | NFR-002-A, NFR-002-B, NFR-002-VOCAB rows with enforcing components |
| Updated Invariants | `vhis/docs4/architecture/invariants.md` | Updated INV-004 enforcing components (new explanation path elements) |
| Filtered MCP Manifest | `vhis/docs4/code-governance/mcp-tool-manifest-b3.1.md` | OBSOLETED rows removed. NEW tools added. |
| Verification Plan | `vhis/docs4/code-governance/verification-plan.md` | Three-tier: structural → regression → behavioral |

## Code Baseline — Scope Table

| Path | Rule |
|---|---|
| `vhis/B1/src/` | **IMMUTABLE**. Never modify. |
| `vhis/B3/src/` | **FROZEN**. Read-only. Do NOT modify any B3 file. All B3 tests must still pass. |
| `vhis/B3.1/src/` | **NEW — write ALL B3.1 code here.** Only new and modified elements. |

## Element Lifecycle — What Changed from B3

### OBSOLETED — MUST NOT use (zero imports must remain)

| B3 Element | Replaced By | Reason |
|---|---|---|
| `ContextAssembler` (shared, in `vhis/B3/src/context_assembler.py`) | `DecisionContextAssembler` + `ExplanationContextAssembler` | T1: Split — 1 element served 2 paths with different content policies |
| Shared `CircuitBreaker` + `RetryHandler` on `LLMVhisAdjudicator` (`vhis/B3/src/circuit_breaker.py`, `retry_handler.py`) | Separate CB/Retry per adjudicator instance | INV-009: failure isolation per path; shared instance couples failure modes |

### ADDED — MUST create in vhis/B3.1/src/

| Module | Class | Transformation | Responsibility | Allowed Caller |
|---|---|---|---|---|
| `explanation_verifier.py` | `ExplanationVerifier` | T2 | Three deterministic gates: section gate (Diagnosis, Policy Limit, Decision labels present), vocabulary gate (terms ⊆ policy vocabulary ∪ resolved facts), instantiation gate (claim-specific values in each section). On any failure → template fallback from resolved facts. | `ExplanationAdjudicator` only |
| `explanation_critic.py` | `ExplanationCritic` | T3 | LLM-based critic for reasoning quality. Returns `{passed: bool, reason: enum}` — VAGUE, UNRELATED, HALLUCINATION. Runs AFTER Verifier passes. | `ExplanationLoopController` only |
| `explanation_loop.py` | `ExplanationLoopController` | T3 | Bounded loop: Verifier → (on pass) Critic → (on pass) output. Max 3 iterations total. On exhaustion → escalate to HITL with template fallback. | `ExplanationAdjudicator` only |
| `explanation_context.py` | `ExplanationContextAssembler` | T1 | Assemble 6-layer prompt for explanation path ONLY. Content policy: policy context text only, no ReAct trace, no tool outputs, history MUST be empty. | `ExplanationAdjudicator` only |
| `decision_context.py` | `DecisionContextAssembler` | T1 | Assemble 6-layer prompt for decision path ONLY. Content policy: full ReAct trace, tool outputs, history. Same as original ContextAssembler for decision path. | `ThoughtHandler` only |
| `decision_adjudicator.py` | `DecisionAdjudicator` | T1 | Decision path adjudicator — split from `LLMVhisAdjudicator`. Own CB/Retry instance. | `ThoughtHandler` |

### MODIFIED — in B3.1/src/ (B3 code unchanged, new instances/redirects)

| Change | Reason |
|---|---|
| `LLMVhisAdjudicator` split into `DecisionAdjudicator` + `ExplanationAdjudicator` with separate CB/Retry per path | T1: separation of concerns. Each adjudicator has own circuit breaker and retry handler instance. |
| `ContextAssembler` → renamed to `DecisionContextAssembler` for decision path | T1: clarity. Explanation path gets own `ExplanationContextAssembler`. |
| NFR-002 split into NFR-002-A (context assembly per path), NFR-002-B (required sections), NFR-002-VOCAB (vocabulary gate) | T5: REQ split — each sub-REQ names enforcing component. Original NFR-002 kept as validation only. |

### FROZEN — MUST NOT modify (read only, proven correct)

All B3/src/ modules not listed as OBSOLETED or MODIFIED: `ThoughtHandler`, `ToolDispatcher`, `Critic`, `EpisodicMemoryStore`, `EventLog`, `IdempotencyCache`, `AtomicCheckpoint`, `LeaseManager`, `DeploymentGate`, `PolicyCore.enforce_business_limits()` (B1), all B1/src/ modules.

## Module Organization — vhis/B3.1/src/ (6 new modules)

| Module | Imports From | Imports From (Read-Only) |
|---|---|---|
| `explanation_verifier.py` | — | B1 `policy_core` (resolved facts for fallback) |
| `explanation_critic.py` | — | B1 `LLMVhisAdjudicator` (LLM call) |
| `explanation_loop.py` | `explanation_verifier`, `explanation_critic` | B3 `critic` (Reflection pattern reference) |
| `explanation_context.py` | — | B3 `context_assembler` (6-layer structure reference) |
| `decision_context.py` | — | B3 `context_assembler` (6-layer structure reference) |
| `decision_adjudicator.py` | `explanation_loop` (routing) | B1 `SafeAiAdjudicator`, `LLMVhisAdjudicator`; B3 `circuit_breaker`, `retry_handler` (new instances) |

## Integration Contracts — B3.1 Wiring

### Explanation Path (NEW)

```
ExplanationAdjudicator.generate_explanation()
  → ExplanationContextAssembler.assemble()         ← own context, policy-only
  → LLM generates explanation
  → ExplanationVerifier.verify(output, context, facts)
    ├─ FAIL → template fallback from resolved facts
    └─ PASS → ExplanationLoopController.run()
               → ExplanationCritic.evaluate()
                 ├─ PASS → output to consumer
                 └─ FAIL (≤3 iterations) → regenerate with specific reason
                    └─ exhausted → HITL + template fallback
```

### Decision Path (UNCHANGED, uses new DecisionAdjudicator)

```
ThoughtHandler.generate()
  → DecisionContextAssembler.assemble()            ← same policy, new name
  → DecisionAdjudicator.evaluate()                  ← split from LLMVhisAdjudicator
  → SafeAiAdjudicator.enforce_business_limits()    ← B1, unchanged
  → APPROVE / DENY / REVIEW
```

### Verifier-Critic Order (INVARIANT)

The Verifier runs BEFORE the Critic. This is structural — not optional:
- Verifier first: deterministic, cheap, catches hallucination and missing sections. No LLM needed.
- Critic second: only runs if Verifier passes. LLM-based, expensive, judges reasoning quality.
- If reversed, Critic might pass a hallucinated explanation → wasted LLM call + unsafe output.

## Key Constraints (B3.1)

| Constraint | Source |
|---|---|
| B1 IMMUTABLE, B3 FROZEN — zero modifications to `vhis/B1/src/` or `vhis/B3/src/` | Scope table |
| OBSOLETED elements have zero imports anywhere in B3.1 | Delta specification |
| No explanation reaches consumer without passing 3 deterministic gates | T2, new guarantee |
| Template fallback always produces faithful output from resolved facts | T2, new guarantee |
| Bounded loop guarantees termination: max 3 iterations, escalate on exhaustion | T3, new guarantee |
| Explanation path context: policy context only, no ReAct trace, history empty | T1, SA-09-12 |
| Verifier runs before Critic — structural ordering | SA-09-16 |
| All B1 + B3 tests pass (regression gate) | Verification plan |
| Separate CB/Retry per adjudicator path | INV-009, T1 |

## Verification Requirements

### Three-Tier Verification (must run in order, gated)

**Tier 1 — Structural** (must pass before Tier 2 runs):
1. `git diff vhis/B1/src/` — zero changes
2. `git diff vhis/B3/src/` — zero changes (FROZEN)
3. `grep -r "ContextAssembler" vhis/B3.1/src/` — zero matches (OBSOLETED element not imported)
4. Every NEW module imported by exactly its declared caller (import graph check)
5. Every module docstring references ADR-005 revision section and transformation

**Tier 2 — Regression** (must pass before Tier 3 runs):
1. All B1 tests pass: `pytest vhis/B1/tests/ -m offline -q` (24 tests)
2. All B3 tests pass: `pytest vhis/B3/tests/ -q` (93 tests)
3. No regression in decision path behavior

**Tier 3 — Behavioral**:
1. `test_NFR_002_explanation_quality_sem()` — faithfulness ≥ 0.60 (same test that triggered revision)
2. Section gate test — Diagnosis, Policy Limit, Decision labels present with non-empty content
3. Vocabulary gate test — inject "deductible" into LLM output → gate rejects → fallback without "deductible"
4. Template fallback test — simulate Verifier failure → fallback contains resolved facts, zero hallucinated terms
5. Bounded loop exhaustion test — force 3 Critic failures → escalation to HITL with fallback

### Invariant test expectations:

| Invariant | Status | Expected |
|---|---|---|
| INV-001..INV-005 | B1 (regression) | Pass — zero changes |
| INV-006..INV-007 | B2 (regression) | Pass — zero changes |
| INV-008..INV-011 | B3 (regression) | Pass — zero changes to harness |
| INV-004 (updated) | B3.1 | ExplanationVerifier enforces path separation on explanation path |

### Test layout:
- B3.1 tests in `vhis/B3.1/tests/`: `test_explanation_verifier.py`, `test_explanation_critic.py`, `test_explanation_loop.py`, `test_explanation_context.py`, `test_decision_context.py`, `test_decision_adjudicator.py`
- B1 regression suite: `vhis/B1/tests/`
- B3 regression suite: `vhis/B3/tests/`

## Default Build Command

```bash
# Tier 1: Structural checks
git diff --exit-code vhis/B1/src/ && git diff --exit-code vhis/B3/src/

# Tier 2: Regression
pytest vhis/B1/tests/ -m offline -q && pytest vhis/B3/tests/ -q

# Tier 3: Behavioral (B3.1 tests)
pytest vhis/B3.1/tests/ -q
```

All tiers must pass. Zero failures. B1 immutable, B3 frozen, B3.1 complete.