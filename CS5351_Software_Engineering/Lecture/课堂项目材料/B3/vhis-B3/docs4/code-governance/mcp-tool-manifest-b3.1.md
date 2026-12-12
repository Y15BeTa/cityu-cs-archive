# MCP Tool Manifest — B3.1 (Filtered)

> **Purpose**: Tool definitions for B3.1 revision build. OBSOLETED tools from B3 are removed. NEW tools from B3.1 transformations are added. Generated from ADR-005 revision (B3.1).
> **Filtered from**: B3 MCP Tool Manifest (`vhis/docs3/code-governance/mcp-tool-manifest.md`)
> **Consumed by**: Plan agent (produces bounded task spec), Build agent (calls tools within permission boundaries)

## OBSOLETED — Removed from Manifest (agent must not see these)

| Removed Tool | B3 Manifest Row | Reason |
|---|---|---|
| (shared `ContextAssembler` tools) | `assemble_context` (allowed caller: ThoughtHandler) | T1: Split into `decision_context_assemble` + `explanation_context_assemble`. Shared assembler removed. |
| (shared `CircuitBreaker` tools) | `call_with_circuit_breaker` (allowed caller: LLMVhisAdjudicator) | T1: Shared CB replaced by per-adjudicator instances. B3.1 creates new CB instances for DecisionAdjudicator and ExplanationAdjudicator. |
| (shared `RetryHandler` tools) | `call_with_retry` (allowed caller: LLMVhisAdjudicator) | T1: Shared retry replaced by per-adjudicator instances. |

## RETAINED — Unchanged from B3 Manifest

| MCP Tool | ADR-005 Source | Allowed Callers | Input Schema |
|---|---|---|---|
| `eventlog_append` | §1 Crash Recovery | ToolDispatcher only | `event_type: ToolInvoked\|ToolResult, tool_name: str, params: dict` |
| `eventlog_replay` | §1 Crash Recovery | Restart handler only | `seq_range: [int, int]` |
| `idempotency_cache` | §1 Crash Recovery | Policy Core only | `key: str, operation: str, result: any` |
| `acquire_lease` | §1 Crash Recovery | Task dispatch only | `task_id: str, worker_id: str, ttl: int` |
| `evaluate_canary` | §3 Deployment Safety | Deployment pipeline only | `model_version: str, traffic_pct: float` |
| `rollback_model` | §3 Deployment Safety | Deployment pipeline only | `target_version: str` |

## ADDED — New B3.1 Tools

| MCP Tool | Transformation | Allowed Callers | Input Schema | Side Effects | Enforces |
|---|---|---|---|---|---|
| `decision_context_assemble` | T1 | `ThoughtHandler` only | `layers: [Layer]` — full 6-layer prompt with ReAct trace, history, tool outputs | Reads B1 pipeline state. No writes. | INV-011 (invariant visibility for decision path) |
| `explanation_context_assemble` | T1 | `ExplanationAdjudicator` only | `layers: [Layer]` — explanation role, required sections, policy context text ONLY, history empty | Reads resolved facts from decision path. No writes. | NFR-002-A (explanation context assembly) |
| `explanation_verify` | T2, T4 | `ExplanationAdjudicator` only | `llm_output: str, policy_context: dict, resolved_facts: dict` | On failure → returns template fallback. Logs gate failure type. | NFR-002-B (sections), NFR-002-VOCAB (vocabulary), ARCH-001 (explanation path) |
| `explanation_critic_evaluate` | T3 | `ExplanationLoopController` only | `explanation: str, resolved_facts: dict` | LLM call. Returns `{passed, reason, feedback}`. Runs only after `explanation_verify` passes. | NFR-002 (reasoning quality, advisory) |
| `explanation_loop_run` | T3 | `ExplanationAdjudicator` only | `explanation: str, max_iter: int` | Calls `explanation_verify` first, then `explanation_critic_evaluate` on pass. Max `max_iter` total. On exhaustion → escalate to HITL. | INV-004 (bounded termination), NFR-002 (escalation) |

## Tool Contract Enforcement (unchanged from B3)

- Every tool invocation is wrapped by WAL (`eventlog_append` before, `eventlog_append` after)
- Caller identity is checked against `allowed_callers` — rejected callers return error
- Every tool invocation is logged to ObservabilityStore with trace_id = claim_id

## Filtered Manifest — What the Agent Sees (B3.1 Build Target)

```
RETAINED (6): eventlog_append, eventlog_replay, idempotency_cache,
              acquire_lease, evaluate_canary, rollback_model

ADDED (5):    decision_context_assemble, explanation_context_assemble,
              explanation_verify, explanation_critic_evaluate,
              explanation_loop_run

OBSOLETED (3): assemble_context, call_with_circuit_breaker,
               call_with_retry
```

The B3.1 coding agent sees 11 tools (6 retained + 5 new). The 3 OBSOLETED tools are invisible.