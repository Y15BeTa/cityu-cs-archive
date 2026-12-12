# Architecture Blueprint: B2 (B1 + Agent Engineering)

> **Purpose**: Agent-internal structure extending B1 Architecture Blueprint (`vhis/docs/architecture-blueprint.md`). Defines how the three authorized patterns (ReAct, Reflection, Reflexion) compose on B1's pipeline.
> **Created**: 2026-07-19
> **Source**: ADR-004, SA.6 slides (SA-06-03, SA-06-13, SA-06-14, SA-06-15, SA-06-24)

---

## 1. Scope — What This Blueprint Adds

This blueprint extends B1 with agent-internal reasoning structure. B1 defined WHAT the system does (pipeline stages). This defines HOW the agent inside the pipeline thinks.

| In Scope (ADD Round 2) | Not In Scope (SA.13 or later) |
|---|---|
| Three loop patterns on B1 pipeline | Production mechanisms (WAL, retry, circuit breaker) |
| New roles: Critic, Memory | Multi-agent orchestration (Supervisor–Worker, Router) |
| Bounded task templates for each pattern | Context assembly and compaction |
| Authority boundaries for agent internals | Canary deployment, replay |

---

## 2. Architectural Drivers

> **Source:** ADR-004, B1 requirements

| Driver | Pattern | Enforced By |
|---|---|---|
| Traceable decision provenance (`GOV-001`) | ReAct | Tool Contract + Skill |
| Agent learns not to repeat violations (`INV-003`) | Reflexion | Skill + MCP Task + Permission |
| No AI bypass (`NFR-001`), Critic–Actor independence (`INV-006`) | Reflection | Permission + Hook |
| Single-agent default (`ARCH-001`) | — | Tool Contract + Permission |

---

## 3. Agent-Internal Architecture

### Pattern Composition on B1 Pipeline

```
                         ┌─────── AGENT INTERNAL (ADD Round 2) ───────┐
                         │                                             │
   ┌─ REACT ─────────────────────────────────────────────────────────┐ │
   │  AI Interpret ─► ThoughtHandler ─► ToolDispatcher ─► Observation│ │
   │       ▲                                          │              │ │
   │       └────────────── (loop) ────────────────────┘              │ │
   └──────────────────────────────────────────────────────────────────┘ │
                         │                                              │
                         ▼                                              │
   ┌─ REFLECTION ───────────────────────────────────────────────────┐  │
   │  AI Output ─► Parse JSON ─► Conflict Checker ─► Critic         │  │
   │       ▲                          │                │             │  │
   │       │                    fail  │           pass │             │  │
   │       └── Revise ────────────────┘                ▼             │  │
   │                                            Accept → Policy Core │  │
   └──────────────────────────────────────────────────────────────────┘ │
                         │                                              │
                         ▼                                              │
   ┌─ REFLEXION ─────────────────────────────────────────────────────┐ │
   │  Policy Core Decision ─► ObservabilityStore ─► Evaluator        │ │
   │       ▲                              │              │            │ │
   │       │                        fail  │         pass │            │ │
   │       │                              ▼              ▼            │ │
   │       │                    EpisodicMemoryStore    Log+continue   │ │
   │       │                         │                                │ │
   │       └── read-only ────────────┘ (INV-007)                      │ │
   └──────────────────────────────────────────────────────────────────┘ │
                         └─────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Pattern | B1 Source |
|---|---|---|---|
| **ThoughtHandler** | Generate next reasoning step (hypothesis, check) | ReAct | AI Interpret |
| **ToolDispatcher** | Select and dispatch tool calls (extract_claim_amount, plan_limit) | ReAct | AI Interpret |
| **Observation** | Capture tool result, feed back to ThoughtHandler | ReAct | AI Interpret |
| **Critic** | Evaluate Proposal against criteria. Return pass/fail with feedback. Structurally independent from Actor. | Reflection | Parse JSON + Conflict Checker |
| **EpisodicMemoryStore** | Store failure lessons, retrieve before next iteration. Read-only in decision context. | Reflexion | ObservabilityStore + CheckpointStore |

---

## 4. New Authority Boundaries

| Role | Allowed | Forbidden | Enforced By |
|---|---|---|---|
| **Critic** | Read Actor output, evaluate against criteria, return {pass, feedback} | Be the same instance as Actor. Self-critique. | Permission (separate role) + Hook (gate after output) |
| **Memory** | Store lessons on failure, retrieve before next run | Write to decision variables. Override decision path. | Permission (memory path blocked — INV-007) |
| **Actor** | Generate proposals, receive feedback, revise | Self-critique (must pass through Critic). Skip memory retrieval. | Tool Contract + Hook |

### Bounded Task Template — ReAct Agent

```python
task = {
    "goal": "Adjudicate claim through ReAct loop",
    "bounded_by": [
        "NFR-001 — every Observation passes through Policy Core",
        "GOV-001 — every Thought and Observation is traceable",
        "Tool Contract — Thought before every tool call, Observation after"
    ],
    "permissions": [
        "Read: clinical notes, architecture artifacts",
        "Call: extract_claim_amount(), plan_limit()"
    ],
    "must_not": [
        "Call two tools without intervening Thought",
        "Skip Observation recording",
        "Bypass Policy Core after tool call"
    ]
}
```

### Bounded Task Template — Reflection Agent

```python
task = {
    "goal": "Critique AI output through Reflection loop",
    "bounded_by": [
        "INV-006 — Critic structurally independent from Actor",
        "INV-002 — malformed output fails closed"
    ],
    "permissions": [
        "Read: Actor output (proposal)",
        "Evaluate: return {pass, feedback}",
        "No write access to decision path"
    ],
    "must_not": [
        "Be the same model instance as Actor",
        "Allow output to exit without passing Critic gate"
    ]
}
```

---

## 5. Permissions

> **Source:** ADR-004, SA.6 slides. Extends B1 Permission Model.

**Default policy: NO READ, NO WRITE — every path explicitly whitelisted.**

| Path | Actor (ReAct) | Critic (Reflection) | Memory (Reflexion) |
|---|---|---|---|
| `AI Interpret output` | Read/Write | Read | — |
| `Parse JSON output` | — | Read | — |
| `Policy Core decision` | — | — | Read (log only) |
| `ObservabilityStore` | Write (Thought/Observation) | — | Read (failure events) |
| `EpisodicMemoryStore` | Read (retrieve lessons) | — | Read/Write |
| `Decision variables` | Read/Write (via Policy Core) | **No access** | **No access** |

---

## 6. Verification

| Pattern | Fit Criterion | Evidence |
|---|---|---|
| ReAct | Every tool call: Thought before, Observation after. No two calls without Thought. | Replay 10 claims, parse trace |
| Reflection | Critic ≠ Actor. pass=false → re-enter loop. Hook fires before accept. | Submit 10 failing proposals |
| Reflexion | Memory entry on failure. Retrieved before next. Persistent across restart. | Trigger failure, check store |
| Single-Agent | count == 1 OR justification + triggers + evidence | Deploy check |

---

## 6.5. Composition Interface Contract

How data flows between patterns in B2. Each arrow is a contract the coding agent must obey.

| From | To | Contract | Enforced By |
|---|---|---|---|
| ReAct Observation | Reflection Proposal | Observation MUST contain structured `{action, amount}` | Tool Contract |
| Reflection Critic (pass) | Policy Core | Critic MUST return `{pass: true}` before `enforce_business_limits` | Hook (no bypass) |
| Policy Core decision | Reflexion Evaluator | Decision MUST include `{action, amount, plan_type, review_flag}` | ObservabilityStore interface |
| EpisodicMemoryStore | ReAct ThoughtHandler | `retrieve()` returns `[{lesson, ...}]`. Read-only context via Skill. MUST NOT write decision variables (INV-007). | Permission gate |

---

## 7. Connection to B1 Blueprint

| B1 Section | ADD Round 2 Extension |
|---|---|
| §3 — System Boundaries | Agent-internal boundaries added (Critic gate, Memory isolation) |
| §4 — Major Components | 3 new components: ThoughtHandler, Critic, EpisodicMemoryStore |
| §5 — Authority Boundaries | 2 new roles: Critic, Memory |
| §6 — Agent Workflow | 2 new task templates: ReAct, Reflection |
| §7 — Permissions | 3-column matrix for agent-internal roles |