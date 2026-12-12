# VHIS Architecture — Evolved Artifacts (docs3)

> **Status**: ADD Round 3 complete. CORE artifacts produced for SA.13 Harness Engineering.

## Purpose

`vhis/docs/` = B1 baseline (Guarded Hybrid + Conflict Checker).
`vhis/docs2/` = B2 (Agent Engineering — three loop patterns).
`vhis/docs3/` = B3 (Harness Engineering — production mechanisms).

Each round adds artifacts. Earlier rounds are immutable — new rounds only add, never modify.

## Architecture Evolution

```
B1 (ADR-001)      B2 (ADR-004)                    B3 (ADR-005)
──────────────────────────────────────────────────────────────────────
Sanitize           Unchanged                        Unchanged
AI Interpret  ───► ReAct loop                 ───► WAL wraps ToolDispatcher
                   ThoughtHandler             ───► Context Assembly
                   ToolDispatcher             ───► Retry + Circuit Breaker
Parse JSON   ───► Reflection Critic input    ───► Critic continues independently
Conflict Chk ───► Reflection Critic gate     ───► Deployment gate (canary)
Policy Core  ───► Final authority            ───► NEVER degraded
                   (unchanged)                   Idempotency key
Observability ──► EpisodicMemoryStore        ───► WAL events linked
Checkpoint   ───► Memory persistence         ───► Atomic write + Lease
                                              ───► Canary rollback preserves state
```

## Contents — ADD Round 3 (SA.13)

### CORE Artifacts

| File | Status |
|---|---|
| `architecture/adr/005-harness-engineering.md` | **Active** — 4 patterns, constraints, fit criteria, immutability, B1/B2 mappings, architecture diagram |
| `architecture/invariants.md` | **Active** — INV-008 (crash survival), INV-009 (failure isolation), INV-010 (deployment gate), INV-011 (invariant visibility) |
| `architecture/trace-matrix.md` | **Active** — harness constraint rows + mechanism → B1/B2 mapping |
| `architecture/memory-design.md` | **Active** — EventLog + IdempotencyCache interfaces |
| `architecture/architecture-blueprint.md` | **Active** — harness layer on B2, composition contracts |
| `architecture/runtime-policy-catalog.md` | **Active** — 6 harness failure modes (RP-015 through RP-020) |

## Reading Order

1. Start: `architecture/adr/005-harness-engineering.md` — understand all four patterns
2. Constraints: `architecture/invariants.md` — what must never break in production
3. Trace: `architecture/trace-matrix.md` — where each mechanism attaches
4. Memory: `architecture/memory-design.md` — WAL and idempotency state
5. Structure: `architecture/architecture-blueprint.md` — harness layer on B2
6. Operation: `architecture/runtime-policy-catalog.md` — failure playbook for production

## Dependency Chain

```
ADR-001 (B1 — Guarded Hybrid)
    ↓
ADR-004 (B2 — Agent Engineering patterns)
    ↓
ADR-005 (B3 — Harness Engineering: Crash Recovery, Resilience, Deployment Safety, Context Assembly)
    ↓
ADR-00N (Future modules) — TBD
```