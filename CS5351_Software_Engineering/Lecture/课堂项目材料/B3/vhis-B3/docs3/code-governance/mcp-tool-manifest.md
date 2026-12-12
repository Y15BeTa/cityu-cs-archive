# MCP Tool Manifest — B3

> **Purpose**: Tool definitions generated from ADR-005. Each architectural constraint becomes an MCP tool with allowed callers, input schema, and side effects.
> **Generated from**: ADR-005 §1-4
> **Consumed by**: Plan agent (produces bounded task spec), Build agent (calls tools within permission boundaries)

---

## Tool Registry

| MCP Tool | ADR-005 Source | Allowed Callers | Input Schema | Side Effects |
|---|---|---|---|---|
| `eventlog_append` | §1 Crash Recovery | ToolDispatcher only | `event_type: ToolInvoked\|ToolResult, tool_name: str, params: dict` | Appends to WAL. Logged. |
| `eventlog_replay` | §1 Crash Recovery | Restart handler only | `seq_range: [int, int]` | Reads WAL. No writes. |
| `idempotency_cache` | §1 Crash Recovery | Policy Core only | `key: str, operation: str, result: any` | Caches result by key. Key collision → REVIEW. |
| `call_with_retry` | §2 Resilience | LLMVhisAdjudicator only | `fn: callable, max_attempts: int, delays: [int]` | Retries on TransientError. Escalates after max. |
| `call_with_circuit_breaker` | §2 Resilience | LLMVhisAdjudicator only | `fn: callable` | Tracks failure count. Opens circuit at 3 fails. Half-open test at 60s. |
| `acquire_lease` | §1 Crash Recovery | Task dispatch only | `task_id: str, worker_id: str, ttl: int` | Acquires TTL lease. Exclusive guarantee. |
| `evaluate_canary` | §3 Deployment Safety | Deployment pipeline only | `model_version: str, traffic_pct: float` | Runs Critic on canary traffic. Gate: SEM1≥0.70, INV 100%, false-approval 0. |
| `rollback_model` | §3 Deployment Safety | Deployment pipeline only | `target_version: str` | Rollback <2min. In-progress claims unaffected. |
| `assemble_context` | §4 Context Assembly | ThoughtHandler only | `layers: [Layer]` | Assembles six-layer prompt. Compact at 85%. Re-inject invariants. |

## Tool Contract Enforcement

- Every tool invocation is wrapped by WAL (`eventlog_append` before, `eventlog_append` after)
- Caller identity is checked against `allowed_callers` — rejected callers return error
- Every tool invocation is logged to ObservabilityStore with trace_id = claim_id

## Relationship to Invariants

| Tool | Enforces |
|---|---|
| `eventlog_append` + `eventlog_replay` | INV-008 (state survives crash) |
| `idempotency_cache` | INV-002 (duplicate prevention) |
| `call_with_retry` + `call_with_circuit_breaker` | INV-009 (failure isolation) |
| `evaluate_canary` + `rollback_model` | INV-010 (deployment gate) |
| `assemble_context` | INV-011 (invariant visibility) |