# Trace Matrix — Harness Engineering (ADD Round 3)

> **Purpose**: New traceability rows for ADD Round 3 — SA.13 Harness Engineering. Extends B1 Trace Matrix and B2 Trace Matrix.
> **Created**: 2026-07-19
> **Source**: ADR-005, SA.13 slides

---

## New Invariants

| REQ ID | Type | Status | Architectural Consequence | Enforcing Component | Test / Evidence | Runtime Monitor |
|---|---|---|---|---|---|---|
| INV-008 | invariant | design | Agent state survives crash — WAL replays, idempotency prevents duplicates | EventLog + IdempotencyCache | Crash simulation: WAL replay, idempotency skip. Atomic write: checkpoint complete or absent. | `wal_write_failure_count` — MUST be 0 |
| INV-009 | invariant | design | Failure isolation — circuit breaker on AI, Policy Core never degraded | CircuitBreaker + Permission | Trigger 3 failures → circuit opens. Policy Core still enforces. Circuit half-opens at 60s. | `circuit_open_count`, `policy_core_degraded` — MUST be 0 |
| INV-010 | invariant | design | Model change requires evaluation gate — canary + gate + rollback | Deployment pipeline + Hook | Deploy degrading model → gate blocks. Rollback <2min. State survives. | `canary_gate_bypass_count` — MUST be 0 |
| INV-011 | invariant | design | Critical invariants visible regardless of context position | ContextAssembler | 30-turn simulation: invariants at ≤200 tokens. Budget ≤2000. | `invariant_visibility_position`, `token_budget_per_turn` |

---

## Mechanism → B1/B2 Mapping

| Mechanism | Pattern | B1 Element | B2 Element | Verification |
|---|---|---|---|---|
| WAL | Crash Recovery | — | ToolDispatcher (ReAct) | Every tool call: before/after WAL entry |
| Idempotency | Crash Recovery | Policy Core (#5), CheckpointStore (#9) | — | Same key → cached result |
| Retry | Resilience | LLMVhisAdjudicator (#2) | ThoughtHandler (fallback) | 3 attempts max, escalating delay |
| Circuit Breaker | Resilience | LLMVhisAdjudicator (#2) | Critic (continues independently) | 3 fails → open, 60s → half-open |
| Canary + Gate | Deployment Safety | LLMVhisAdjudicator (#2) | Critic (Reflection) | 5% traffic, SEM1≥0.70 gate |
| Replay | Deployment Safety | ObservabilityStore (#8) | — | 100 claims, old vs new comparison |
| Context Assembly | Context Assembly | AI Interpret (#2) | ThoughtHandler (ReAct) | 6 layers, compact at 85%, re-inject INV |