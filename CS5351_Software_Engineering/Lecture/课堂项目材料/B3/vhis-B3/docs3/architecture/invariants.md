# Invariant Register — Harness Engineering (ADD Round 3)

> **Purpose**: New invariants created during ADD Round 3 — SA.13 Harness Engineering. Extend B1 Invariant Register (`vhis/docs/architecture/invariants.md`) and B2 Invariant Register (`vhis/docs2/architecture/invariants.md`).
> **Created**: 2026-07-19
> **Source**: ADR-005, SA.13 slides

---

## INV-008: Agent State Survives Process Restart

| Field | Value |
|---|---|
| **Statement** | Agent state shall survive process restart. WAL replays uncommitted events; idempotency prevents duplicates on re-execution. |
| **Source Requirement** | GOV-001 (traceability) — extended: WAL events are the raw audit evidence for every tool call. |
| **Enforcing Component** | EventLog (WAL) + IdempotencyCache. WAL writes before every tool call via ToolDispatcher (B2 ReAct). Idempotency key (`claim_id`) on every state-mutating operation via Policy Core (B1 #5) + CheckpointStore (B1 #9). |
| **Verification Method** | Simulate crash after WAL write but before tool completion. Restart: WAL replays ToolInvoked without ToolResult → re-issue with idempotency → cached result returned, no duplicate. Atomic write: checkpoint complete or absent, never partial. |
| **Fallback if Violated** | If WAL write fails → route claim to REVIEW (fail-closed). If idempotency key collision → REVIEW. |

**Extends**: B1 CheckpointStore (per-claim state), B2 EpisodicMemoryStore (agent learning)

---

## INV-009: Failure Isolation — No Cascade

| Field | Value |
|---|---|
| **Statement** | Failure in one component shall not cascade to others. Circuit breaker isolates failing AI calls. Policy Core shall never be degraded — deterministic enforcement runs regardless. |
| **Source Requirement** | NFR-001 (no AI bypass) — extended: AI unavailability must not block Policy Core. ARCH-001 (AI not final authority) — reinforced. |
| **Enforcing Component** | CircuitBreaker (wraps LLMVhisAdjudicator, B1 #2). When open: ThoughtHandler (B2 ReAct) uses cached/fallback. Critic (B2 Reflection) continues independently — structural validation does not need AI. Permission: Policy Core (B1 #5) never degraded. |
| **Verification Method** | Trigger 3 AI failures in 10s → circuit opens. Assert: Policy Core still enforces limits. Assert: ThoughtHandler uses cached result. Assert: Circuit half-opens after 60s, test call succeeds → closes. |
| **Fallback if Violated** | If circuit breaker fails to open → route claim to REVIEW. If Policy Core is degraded → halt deployment. |

---

## INV-010: Model Change Requires Evaluation Gate

| Field | Value |
|---|---|
| **Statement** | No model change shall deploy to 100% traffic without passing an evaluation gate. Canary (5%) → gate (SEM1≥0.70, INV 100%, false-approval 0) → promote or rollback <2min. |
| **Source Requirement** | NFR-002 (explanation quality) — extended: model changes must re-verify quality before deployment. GOV-001 (traceability) — every deployment decision logged. |
| **Enforcing Component** | Deployment pipeline + Hook (evaluation gate before promote). Critic (B2 Reflection) runs on canary traffic. Rollback uses CheckpointStore (B1 #9) — in-progress claims unaffected. |
| **Verification Method** | Deploy model with intentional SEM1 degradation. Assert: canary gate blocks promotion. Assert: rollback completes <2min. Assert: in-progress claims survive (checkpoint state independent of model version). |
| **Fallback if Violated** | If canary gate bypassed → halt deployment, rollback, re-open ADR-005. |

---

## INV-011: Critical Invariants Visible Regardless of Context Position

| Field | Value |
|---|---|
| **Statement** | Critical invariants (INV-001, INV-002, INV-006, INV-007, INV-008) shall remain visible to the agent regardless of context position or turn count. Re-injection after compaction guarantees invariant presence at position ≤200 tokens. |
| **Source Requirement** | NFR-COST-001 (token budget ≤2000) — context assembly enforces budget without losing invariants. |
| **Enforcing Component** | ContextAssembler — assembly pipeline runs every turn via ThoughtHandler (B2 ReAct). Compaction at 85% budget: `compact()` returns `{summary, retained_invariants}`. Re-injection appends invariants at top of compacted history. |
| **Verification Method** | Run 30-turn agent simulation. Assert: at turn 30, all critical invariants visible in context. Assert: invariants at position ≤200 tokens (within model attention range). Assert: budget ≤2000 tokens per turn. |
| **Fallback if Violated** | If invariant visibility drops → force re-injection, log violation, re-open ADR-005. |

---

## Relationship to B1/B2 Invariant Registers

| Round | Invariants | Extended By |
|---|---|---|
| B1 (docs/) | INV-001 through INV-005 | — |
| B2 (docs2/) | INV-006 (Critic–Actor independence), INV-007 (memory path blocked) | INV-004 principle applied inside agent |
| B3 (docs3/) | INV-008 (crash survival), INV-009 (failure isolation), INV-010 (deployment gate), INV-011 (invariant visibility) | INV-002 (idempotency key), INV-006 (Critic continues independently), INV-007 (no path conflict with WAL write-only EventLog) |