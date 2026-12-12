# Memory / State Design — Harness Engineering (ADD Round 3)

> **Purpose**: Extend B1 CheckpointStore and B2 EpisodicMemoryStore with harness-level state management: WAL EventLog and IdempotencyCache.
> **Created**: 2026-07-19
> **Source**: ADR-005 §1, SA.13 Part 1

---

## New Component: EventLog (WAL)

| Field | Value |
|---|---|
| **State contents** | `{seq, event_type, tool_name, params, timestamp, result}` — append-only sequence of tool invocations and results |
| **Write policy** | `EventLog.append("ToolInvoked", params)` before every `ToolContract.call()`. `EventLog.append("ToolResult", result)` after tool returns. |
| **Retrieval policy** | On restart: replay WAL. Find `ToolInvoked` without matching `ToolResult` → re-issue with idempotency key. |
| **Ownership** | EventLog — separate from ObservabilityStore (audit) and EpisodicMemoryStore (learning) |
| **Retention** | Rotated after claim finalization + 90 days |

### Interface Contract

| Interface | Responsibility | B1/B2 Code Mapping | Constraint |
|---|---|---|---|
| `append(event_type, tool_name, params)` | Write event before tool execution | Wraps ToolDispatcher (B2 ReAct) — every `ToolContract.call()` | Write MUST happen BEFORE tool call |
| `replay(seq_range)` | Replay events on restart | Called by restart handler | Paired by sequence number |
| `find_incomplete()` | Find ToolInvoked without ToolResult | Called during WAL replay | Used for crash recovery |

---

## New Component: IdempotencyCache

| Field | Value |
|---|---|
| **State contents** | `{key: result}` — key = `claim_id|operation`, result = cached output |
| **Write policy** | On first call: compute, cache by key. On retry: lookup key → return cached result. |
| **Ownership** | IdempotencyCache — co-located with Policy Core (B1 #5) and CheckpointStore (B1 #9) |

### Interface Contract

| Interface | Responsibility | B1/B2 Code Mapping | Constraint |
|---|---|---|---|
| `cache(key, result)` | Store result by idempotency key | Wraps Policy Core.enforce_business_limits() output | Key collision → REVIEW |
| `lookup(key)` | Return cached result or None | Called before every state-mutating operation | Same key → same result |

---

## Relationship to B1/B2 Memory Design

| Component | B1 | B2 | B3 |
|---|---|---|---|
| ObservabilityStore | Audit trail | Extended: reflexion_failure phase | Extended: WAL events linked to audit |
| CheckpointStore | Per-claim state | Extended: memory persistence | Extended: atomic write + lease |
| EpisodicMemoryStore | — | Agent learning | Extended: WAL protects memory writes |
| EventLog | — | — | **New**: WAL for crash recovery |
| IdempotencyCache | — | — | **New**: duplicate prevention |