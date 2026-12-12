# ADR-005: Harness Engineering — Production Reliability and Context Management

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Date** | 2026-07-19 |
| **Supersedes** | None |
| **Built on** | ADR-001 (Guarded Hybrid B1), ADR-004 (Agent Engineering B2) |

---

## Driving Requirements

| REQ ID | Why This Decision Matters |
|---|---|
| REQ-VHIS-GOV-001 | Every tool call must be traceable — WAL provides the raw audit evidence |
| REQ-VHIS-INV-002 | Every state-mutating operation must be idempotent — crash recovery depends on it |
| REQ-VHIS-ARCH-001 | AI is advisory, not final authority — HITL enforces this at the human boundary |
| REQ-VHIS-NFR-001 | No AI bypass of deterministic checks — circuit breaker degrades safely, Policy Core never degraded |
| REQ-VHIS-NFR-COST-001 | Token budget ≤ 2000 — context assembly enforces this per turn |

---

## Context

B2 (ADR-004) defined three loop patterns on B1's pipeline. The agent reasons, critiques, and learns. But B2's agent is a prototype — it has no crash recovery, no failure isolation, no context management. Deploy it to production and three questions arise:

1. Server restarts mid-claim → what was the agent doing? (Crash Recovery Pattern)
2. Model API returns 503 → does the agent retry, degrade, or crash? (Resilience Pattern)
3. Agent at turn 30 ignores `INV-001` → why did the rule become invisible? (Context Assembly)

ADD Round 3 (Harness Engineering) answers all three through four named patterns.

---

## ADD Round 3 — Decomposition

| ADD Step | Applied to B2's Agent | Result |
|---|---|---|
| 1. Review Inputs | B2 patterns (ReAct, Reflection, Reflexion) operate on B1 pipeline — no production mechanisms | Three new concerns: survive crashes, handle failures, manage context |
| 2. Select Drivers | GOV-001 (traceability), INV-002 (idempotency), ARCH-001 (human boundary), NFR-COST-001 (token budget) | Four drivers → four patterns needed |
| 3. Decompose Elements | Add harness layer wrapping B1/B2 elements | EventLog (wraps ToolDispatcher). IdempotencyCache (wraps Policy Core + CheckpointStore). CircuitBreaker (wraps LLMVhisAdjudicator). ContextAssembler (wraps ThoughtHandler) |
| 4. Choose Design Concepts | Four named patterns from classical catalogs | Crash Recovery Pattern (ARIES, 1992), Resilience Pattern (Nygard, 2007), Deployment Safety Pattern (Humble & Farley, 2010), Context Assembly (LangGraph/Claude Code, 2024-2025) |
| 5. Instantiate | Patterns → elements with B1/B2 authority boundaries | WAL before every tool call. Idempotency on every state mutation. Circuit breaker on AI calls — Critic continues independently. Context layers with priority and trim policy. |
| 6. Record Decisions | Each pattern → constraint entry + fit criterion + immutability + new invariants | This ADR captures all four patterns. INV-008 through INV-011 added. |
| 7. Evaluate | Fit criteria are automated verification tests | Crash simulation, replay verification, context budget enforcement |

---

## Final Architecture: B3 (B2 + Harness Engineering)

### Harness Layer on B2

```
┌──────────────────── HARNESS (ADD Round 3) ────────────────────┐
│                                                                 │
│  ┌─ CRASH RECOVERY PATTERN ──────────────────────────────────┐ │
│  │  [WAL] ──before──► ToolDispatcher ──after──► [WAL]        │ │
│  │  Policy Core ──► [Idempotency: claim_id]                  │ │
│  │  CheckpointStore ──► [Atomic Write]                       │ │
│  │  CheckpointStore ──► [Lease: acquire before load]         │ │
│  └───────────────────────────────────────────────────────────┘ │
│                              │                                   │
│  ┌─ RESILIENCE PATTERN ──────────────────────────────────────┐ │
│  │  LLMVhisAdjudicator ──► [Retry: 3×, 2s/4s/8s]            │ │
│  │  LLMVhisAdjudicator ──► [Circuit Breaker: 3 fail → open]  │ │
│  │  Policy Core ─── NEVER DEGRADED ───► enforce always      │ │
│  └───────────────────────────────────────────────────────────┘ │
│                              │                                   │
│  ┌─ DEPLOYMENT SAFETY PATTERN ───────────────────────────────┐ │
│  │  New Model ──► [Canary 5%] ──► [Gate: SEM1≥0.70]         │ │
│  │  Gate fail ──► [Rollback <2min]                           │ │
│  │  ObservabilityStore ──► [Replay: old vs new]              │ │
│  └───────────────────────────────────────────────────────────┘ │
│                              │                                   │
│  ┌─ CONTEXT ASSEMBLY ────────────────────────────────────────┐ │
│  │  [6 Layers] ──► [Deduplicate] ──► [Prioritize]            │ │
│  │  ──► [Budget] ──► [Compact at 85%] ──► [Re-inject INV]   │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Architectural Elements — ADD Round 3

| Element | Responsibility | Pattern | Extends (B1/B2) | Interface |
|---|---|---|---|---|
| EventLog | Append ToolInvoked/ToolResult before/after every tool call | Crash Recovery | ToolDispatcher (B2 ReAct) | `append(event_type, params)` |
| IdempotencyCache | Cache result by claim_id; skip on retry | Crash Recovery | Policy Core (B1 #5) + CheckpointStore (B1 #9) | `cache(key, result)`, `lookup(key)` |
| CircuitBreaker | Three-state: CLOSED→OPEN→HALF_OPEN | Resilience | LLMVhisAdjudicator (B1 #2) | `call(fn)`, `state()` |
| ContextAssembler | Six-layer prompt, compact at 85%, re-inject invariants | Context Assembly | ThoughtHandler (B2 ReAct) | `assemble(layers)`, `compact(history)` |

---

## Decisions

### 1. Crash Recovery Pattern

| Constraint | Enforced By | Operates Through |
|---|---|---|
| `EventLog.append("ToolInvoked")` MUST execute before every tool call | Tool Contract — every `ToolContract.call()` wrapped with WAL | ToolDispatcher (B2 ReAct) |
| Every state-mutating operation MUST declare idempotency key (`claim_id`) | Tool Contract — operations without key rejected | Policy Core (B1 #5) + CheckpointStore (B1 #9) |
| Checkpoint writes MUST use temp-file + atomic rename | Code review gate — direct writes flagged | CheckpointStore (B1 #9) |
| Task execution MUST acquire TTL lease; check validity before each action | Task dispatch — lease acquired before task begins | CheckpointStore (B1 #9) |

**Fit criteria**: Every tool call has WAL before/after. Same key+input → cached result. Atomic write: checkpoint complete or absent, never partial. Two workers: only one holds valid lease.

**Immutability**:

| CAN modify | CANNOT modify |
|---|---|
| WAL storage backend, format | WAL write MUST happen BEFORE tool call |
| Idempotency key format | Every state mutation MUST have key; same key → cached result |
| Temp file location | Write directly to real file (bypass atomic rename) |
| TTL duration | Two workers with valid lease on same task |

### 2. Resilience Pattern

| Constraint | Enforced By | Operates Through |
|---|---|---|
| Retry bounded: max 3 attempts, delays [2,4,8]s. Escalate to fail-closed after max. | Tool Contract | LLMVhisAdjudicator._call_model() (B1 #2). NOT: enforce_business_limits() (Catastrophic). |
| Circuit breaker: open after 3 failures in 10s. Half-open test after 60s. | Hook (pre-call check) | LLMVhisAdjudicator (B1 #2). When open: ThoughtHandler (B2) uses cached/fallback. Critic (B2 Reflection) continues independently. |
| Degrade: safety survives. Policy Core never degraded. | Permission | Policy Core (B1 #5). Explanation path may degrade (SEM1/SEM2 skipped). |

**Fit criteria**: Retry: 3 attempts max, escalating delay. Circuit breaker: open at 3 failures, half-open test at 60s. Degrade: `enforce_business_limits` runs regardless of circuit state.

**Immutability**:

| CAN modify | CANNOT modify |
|---|---|
| Retry delays, max attempts | Retry on Catastrophic failures |
| Circuit breaker open timeout | Circuit breaker on Policy Core |
| Degradation scope | Degrade Policy Core |

### 3. Deployment Safety Pattern

| Constraint | Enforced By | Operates Through |
|---|---|---|
| Canary: 5% traffic to new model | Deployment pipeline | LLMVhisAdjudicator (B1 #2) — model instance swap |
| Gate: SEM1≥0.70, INV satisfaction 100%, false-approval 0 | Hook (evaluation gate before promote) | Critic (B2 Reflection) — runs on canary traffic |
| Rollback: <2 minutes, in-progress claims unaffected | Deployment pipeline | CheckpointStore (B1 #9) — state survives rollback |
| Replay: load historical claims, compare old vs new model | ObservabilityStore (B1 #8) | `ObservabilityStore.replay_decision()` |

**Fit criteria**: Canary: 5% traffic gate. Gate: SEM1≥0.70, 100% invariant, 0 false-approval. Rollback: <2min. Replay: 100 claims compared, differences documented.

### 4. Context Assembly

| Constraint | Enforced By | Operates Through |
|---|---|---|
| Six-layer prompt: System (never trimmed), Instructions (never trimmed), Retrieved (relevance), History (compacted at 85%), State (injected on resume), User (always present) | ContextAssembler — assembly pipeline runs every turn | ThoughtHandler (B2 ReAct) — agent receives assembled context |
| Compaction: history summarized to ~200 tokens when budget hits 85% | Compaction pipeline — triggered by token budget monitor | AI Interpret (B1 #2) — summary via LLM call |
| Re-injection: INV-001/INV-006/INV-007 appended at top of compacted history | Compaction contract — `compact()` returns `{summary, retained_invariants}` | ThoughtHandler (B2 ReAct) — invariants visible regardless of turn count |

**Fit criteria**: Budget ≤2000 tokens per turn. After compaction, invariants visible at position ≤200. Compaction triggered at 85% budget.

---

## New Invariants

| Invariant | Statement | Enforcing Component |
|---|---|---|
| INV-008 | Agent state shall survive process restart — WAL replays uncommitted events; idempotency prevents duplicates | EventLog + IdempotencyCache |
| INV-009 | Failure in one component shall not cascade — circuit breaker isolates; Policy Core never degraded | CircuitBreaker + Permission |
| INV-010 | Model change shall not deploy without evaluation gate — canary + gate + rollback <2min | Deployment pipeline + Hook |
| INV-011 | Critical invariants shall remain visible regardless of context position — re-injection after compaction | ContextAssembler |

Full entries: `vhis/docs3/architecture/invariants.md`

---

## B1/B2 Element Mappings

| Harness Mechanism | Extends | B1 Element # | B2 Element |
|---|---|---|---|
| WAL | ToolDispatcher | — | ReAct loop |
| Idempotency | Policy Core + CheckpointStore | #5, #9 | — |
| Atomic Write | CheckpointStore | #9 | — |
| Lease | CheckpointStore | #9 | — |
| Retry | LLMVhisAdjudicator | #2 | ThoughtHandler (fallback) |
| Circuit Breaker | LLMVhisAdjudicator | #2 | Critic (continues independently) |
| Canary + Gate | LLMVhisAdjudicator + Critic | #2 | Reflection gate |
| Replay | ObservabilityStore | #8 | — |
| Context Assembly | AI Interpret + ThoughtHandler | #2 | ReAct loop |

---

## Consequences

| Easier | Harder |
|---|---|
| Every mechanism has a fit criterion — crash recovery, resilience, and context are verifiable | WAL adds latency overhead before every tool call |
| Immutability boundaries protect Policy Core and invariants from degradation | Context assembly adds per-turn processing cost |
| Named patterns from classical catalogs — students recognize the lineage | Three pattern layers (B1→B2→B3) — integration complexity |

---

## Re-Open Triggers

| Trigger | Threshold |
|---|---|
| WAL write failure rate >0 | Re-open ADR-005 |
| Circuit breaker opens >5 times/day | Investigate underlying failure cause |
| Canary gate blocks deployment >3 consecutive attempts | Re-evaluate gate thresholds |
| Context compaction loses invariant visibility | Re-open ADR-005 — compaction contract violated |