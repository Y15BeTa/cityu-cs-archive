# Runtime Policy Catalog — Harness Engineering (ADD Round 3)

> **Purpose**: Failure playbook for production harness mechanisms. Extends B1 Runtime Policy Catalog and B2 Runtime Policy Catalog.
> **Created**: 2026-07-19
> **Source**: ADR-005 §1-4, SA.13 Parts 1-3

---

## RP-015: WAL Write Failure

| Field | Value |
|---|---|
| **Trigger** | `EventLog.append()` fails — disk full, permission error |
| **System Action** | Route claim to REVIEW immediately. Do not execute tool call — state unknown without WAL record. |
| **Evidence Captured** | `ObservabilityStore.log_interaction(phase="wal_failure")` with error detail |
| **Decision** | Fail-closed. No WAL → no execution. |
| **Escalation** | `wal_write_failure_count > 0` → re-open ADR-005 |

## RP-016: Circuit Breaker Open

| Field | Value |
|---|---|
| **Trigger** | 3 LLMVhisAdjudicator failures in 10s → circuit OPEN |
| **System Action** | ThoughtHandler uses cached/fallback. Critic continues independently. Policy Core runs — never degraded. |
| **Evidence Captured** | Circuit state transitions logged. `explanation_verified: false` when AI unavailable. |
| **Decision** | Degrade AI-sourced components. Safety components unchanged. |
| **Escalation** | Circuit opens >5×/day → investigate underlying failure. OPEN >10 min → alert. |

## RP-017: Canary Gate Blocks Deployment

| Field | Value |
|---|---|
| **Trigger** | SEM1 < 0.70 on canary traffic, OR invariant violation detected, OR false-approval >0 |
| **System Action** | Automatic rollback <2 min. In-progress claims unaffected (checkpoint state independent of model). |
| **Evidence Captured** | SEM1 scores, invariant check results, false-approval count. Deployment log. |
| **Decision** | Block promotion. Keep current model. |
| **Escalation** | 3 consecutive blocked deployments → re-evaluate gate thresholds. Re-open ADR-005 if gate is too strict or too loose. |

## RP-018: Context Compaction Loses Invariant Visibility

| Field | Value |
|---|---|
| **Trigger** | After compaction, critical invariants at position >200 tokens. |
| **System Action** | Force re-injection. Log compaction quality. |
| **Evidence Captured** | `invariant_visibility_position` metric. Compaction summary text. |
| **Decision** | Re-inject invariants. If persistent → flag compaction contract as violated. |
| **Escalation** | INV-011 violated → re-open ADR-005. |

## RP-019: Idempotency Key Collision

| Field | Value |
|---|---|
| **Trigger** | Same `claim_id|operation` key returns different results — indicates key collision or data corruption. |
| **System Action** | Route claim to REVIEW. Log collision. |
| **Evidence Captured** | Both results logged. Key, operation, timestamps. |
| **Decision** | Fail-closed — do not trust either result. |
| **Escalation** | Any collision → investigate key generation. ADR-005 re-opened if systematic. |

## RP-020: Lease Expiry During Execution

| Field | Value |
|---|---|
| **Trigger** | `lease.is_valid()` returns false mid-execution — another worker claimed the task. |
| **System Action** | Current worker aborts. Loads checkpoint to verify state. Checkpoint shows other worker's progress → reconcile. |
| **Evidence Captured** | Lease expiry timestamp, worker IDs, checkpoint state at expiry. |
| **Decision** | Abort current execution. Reconcile from checkpoint. Re-acquire lease if task still pending. |
| **Escalation** | If lease repeatedly expires before task completes → increase TTL. If two workers hold valid lease simultaneously → INV-008 violated.