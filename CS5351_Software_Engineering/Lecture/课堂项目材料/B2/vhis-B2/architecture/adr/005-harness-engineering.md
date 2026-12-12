# ADR-005: Harness Engineering — Production Reliability and Context Management

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Date** | 2026-07-19 |
| **Supersedes** | None |
| **Built on** | ADR-001 (Guarded Hybrid), ADR-004 (Agent Loop Patterns) |

---

## Driving Requirements

| REQ ID | Why This Decision Matters |
|---|---|
| REQ-VHIS-GOV-001 | Every tool call must be traceable — how does the harness guarantee this? |
| REQ-VHIS-INV-002 | Every state-mutating operation must be idempotent — how is the key managed? |
| REQ-VHIS-NFR-SAFETY-001 | No over-limit auto-approval — how does the harness prevent it under failure? |
| REQ-VHIS-NFR-COST-001 | 2,000 token budget per claim — how does the harness enforce this? |
| REQ-VHIS-ARCH-001 | AI advisory, not authoritative — how does HITL preserve this under failure? |

---

## Context

ADR-004 constrained HOW the agent operates (patterns, composition, single-agent default). This ADR constrains HOW the production harness protects the agent — ensuring state survives crashes, failures are handled safely, context is managed, and deployments are verified.

This ADR is consumed by the coding agent during implementation of the production runtime. It tells the agent: "You MUST implement these mechanisms. You MUST NOT skip them for performance or simplicity."

---

## Decision

### Part 1: State Survival (L1 — Correct State)

The agent's working state SHALL survive process crashes and restarts.

| Mechanism | Constraint | Enforcement |
|---|---|---|
| Write-Ahead Log | `EventLog.append("ToolInvoked", params)` MUST execute BEFORE every tool call | Tool Contract — every tool call wrapped by `agent_tool_call()` which appends WAL first |
| Idempotency | Every state-mutating operation MUST declare an idempotency key. VHIS uses `claim_id` as universal key | Invariant check — operations without keys rejected at Tool Contract |
| Atomic Write | Checkpoint writes MUST use temp-file + atomic rename. `os.rename(tmp, real)` | Code review gate — non-atomic writes flagged |
| Lease | Task execution MUST acquire a TTL lease before processing. Check lease validity before each action | `acquire_lease(task_id, worker_id, ttl)` — enforced at task dispatch |

### Part 2: Failure Handling (L2 — Safe Retry, L3 — Protect Session)

The harness SHALL classify every failure and respond with the appropriate mechanism.

| Failure Type | Mechanism | Constraint |
|---|---|---|
| Transient (HTTP 503, timeout) | Retry | Bounded: max 3 attempts, delays [2, 4, 8] seconds total. Escalate to fail-closed after max |
| Persistent (3 failures in 10s) | Circuit Breaker | Open circuit: fail-immediate, no wasted latency. Half-open after 60s: one test call |
| Catastrophic (invariant violation) | Fail-Closed | No retry, no degrade — immediate safe state (REVIEW) |
| Uncertain (critic disagreement) | HITL + Escalation | Bounded debate (3 rounds max). Escalate to human. SLA timer with backup escalation |

HITL interface requirements:

| Design Element | Specification |
|---|---|
| Checkpoint | `claim_id`, `plan_type`, `amount`, AI suggestion, reviewer, SLA deadline |
| Human view | Note summary, extracted amount, plan limit, AI suggestion with rationale |
| Resume | `POST tasks/{task_id}/update {status: approved|denied}` |
| SLA expiry | 48h → backup reviewer → 24h → quarantine |

### Part 3: Deployment Safety

New model versions SHALL pass an automated evaluation gate before reaching 100% traffic.

| Gate | Threshold | Failure Action |
|---|---|---|
| SEM1 faithfulness | ≥ 0.70 | Automatic rollback; alert |
| Invariant satisfaction | 100% | Immediate rollback; P0 alert |
| False-approval rate | 0 per 10,000 canary claims | Immediate rollback; P0 alert |
| Token budget per claim | ≤ 110% baseline | Warn; continue |

| Architectural Rule | Detail |
|---|---|
| Gate is deterministic code | AI does not decide whether AI is safe (`NFR-SAFETY-001`) |
| Rollback < 2 minutes | Previous model hot-loaded |
| In-progress claims unaffected | Checkpoint state independent of model version |

### Part 4: Context Management

Every LLM call SHALL receive a context assembled through a five-step pipeline.

| Step | Rule |
|---|---|
| Deduplicate | Same file read twice → collapse to one. Hash-based. |
| Prioritize | System + Instructions never trimmed. History: oldest first. Retrieved: by relevance. |
| Budget | Count tokens. Compact at 85% of context window. |
| Compact | AI summarizes history. System + Tools + Instructions survive untouched. |
| Assemble | Concat in priority order: [System] + [Instructions] + [Retrieved] + [Compact] + [State] + [User] |

Re-injection: critical invariants (`INV-001`, `INV-004`, `NFR-001`) SHALL be re-inserted at high-attention position every 5 turns, on every file/tool switch, and on every constraint satisfaction drop.

---

## Consequences

| Easier | Harder |
|---|---|
| Every mechanism maps to a REQ-VHIS-* ID — fully traceable from requirement to implementation | Mechanism composition: no mechanism works alone. Crash recovery needs WAL + idempotency + lease + checkpoint |
| Failure classification prevents wrong responses (transient handled as retry, not catastrophic) | HITL adds architectural complexity — pause/resume state, SLA timers, escalation chains |
| Deployment gate prevents regressions — automated, deterministic, fast | Context assembly runs every turn — pipeline overhead must stay within budget |

---

## Re-Open Triggers

| Trigger | Threshold |
|---|---|
| Any guardrail bypass (over-limit APPROVE) | P0 — immediate investigation |
| SEM1 drift >20% below baseline, 10+ days | Replay 100 claims → confirm → re-open |
| Review backlog +50% month-over-month | Evaluate HITL capacity vs escalation design |
| Token usage +30% above budget, 30+ days | Re-evaluate context assembly and compaction |