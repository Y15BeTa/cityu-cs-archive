# ADR-004: Agent Engineering — Loop Patterns and Single-Agent Default

| Field | Value |
|---|---|
| **Status** | Accepted |
| **Date** | 2026-07-19 |
| **Supersedes** | None |
| **Built on** | ADR-001 (Guarded Hybrid), B1 Invariant Register |

---

## Driving Requirements

| REQ ID | Why This Decision Matters |
|---|---|
| REQ-VHIS-GOV-001 | Traceable decision provenance — which pattern produces the trace? |
| REQ-VHIS-INV-003 | Agent learns not to repeat safety violations — which pattern enables memory? |
| REQ-VHIS-ARCH-001 | AI is advisory, not authoritative — which pattern enforces the supervisor boundary? |

---

## Context

ADR-001 chose Candidate B1 (Guarded Hybrid + Conflict Checker): AI interprets, deterministic code decides. B1's agent (`SafeAiAdjudicator.process()`) is a monolithic single bounded planner — sanitize → call AI → enforce. This works at the architecture level.

ADD Round 2 (SA.6 Agent Engineering) asks: HOW should this agent reason internally? We have three concerns — explore (discover evidence through tool interaction), critique (verify output quality), learn (remember past mistakes) — and B1's monolithic agent addresses none of them. Three patterns address all three simultaneously.

This ADR is consumed by the coding agent during implementation. It tells the agent what it MUST implement, what it MAY modify, what it MUST NOT touch, and how conformance is verified.

---

## ADD Round 2 — Decomposition

| ADD Step | Applied to B1's Agent | Result |
|---|---|---|
| 1. Review Inputs | Monolithic `process()` — single call chain through AI Interpret | Three concerns: explore, critique, learn — not separable into one loop |
| 2. Select Drivers | GOV-001, INV-003, ARCH-001 + new ASRs (verify outputs, independent critic, episodic memory) | Four drivers → need all three patterns simultaneously |
| 3. Decompose Elements | Split reasoning across B1 elements + add new | Thought→Action→Observation loop (extends AI Interpret). Independent Critic (extends Parse JSON + Conflict Checker). Episodic Memory Store (extends ObservabilityStore) |
| 4. Choose Design Concepts | Three loop patterns address three drivers | ReAct (explore), Reflection (critique), Reflexion (learn) — all three selected |
| 5. Instantiate | Patterns → elements with authority boundaries. New invariants created. | Critic structurally independent from Actor → `INV-006`. Memory retrieval path blocked from decision path → `INV-007`. Every Observation passes through Policy Core (`NFR-001`). |
| 6. Record Decisions | Each pattern → constraint entry + fit criterion + immutability | This ADR captures all four constraints |
| 7. Evaluate | Fit criteria are automated verification tests | Replay 10 claims, parse trace, assert pattern structure holds (not yet executed — design only) |

---

## Final Architecture: B2 (B1 + Agent Engineering)

### Pattern Composition on B1 Pipeline

```mermaid
flowchart TB
    subgraph B1["B1 Pipeline (ADR-001)"]
        A[Claim Note] --> B[Sanitize]
        B --> C[AI Interpret]
        C --> D[Conflict Checker]
        D -->|Agree| E[Policy Core]
        D -->|Disagree| R1[REVIEW]
        E -->|Safe| F[APPROVE / DENY]
        E -->|Over limit| R1
    end
    subgraph REACT["ReAct Pattern"]
        C --> G[ThoughtHandler]
        G --> H[ToolDispatcher]
        H --> I[Observation]
        I --> G
    end
    subgraph REFLECTION["Reflection Pattern"]
        C --> J[Parse JSON]
        J --> K[Conflict Checker]
        K --> L{Critic}
        L -->|"INV-006 pass"| E
        L -->|"INV-002 fail"| R1
        L -->|fail| C
    end
    subgraph REFLEXION["Reflexion Pattern"]
        E --> M[ObservabilityStore]
        M --> N{Evaluator}
        N -->|failure| O[EpisodicMemoryStore]
        N -->|success| P[Log + continue]
        O -->|"INV-007 read-only"| G
    end
```

### Architectural Elements — ADD Round 2

| Element | Responsibility | Pattern | Source in B1 | New or Extended |
|---|---|---|---|---|
| **ThoughtHandler** | Generate next reasoning step (hypothesis, what to check) | ReAct | AI Interpret | Extended — B1's monolithic `evaluate()` becomes structured loop |
| **ToolDispatcher** | Select and dispatch tool calls (extract_claim_amount, plan_limit) | ReAct | AI Interpret | Extended — tool selection was implicit in B1 |
| **Observation** | Capture tool result, feed back to ThoughtHandler | ReAct | AI Interpret | Extended — B1 logged results but didn't loop |
| **Critic** | Evaluate proposal against criteria. Return pass/fail. Structurally independent from Actor. | Reflection | Parse JSON + Conflict Checker | Extended — B1 gates check format; Critic checks semantic quality |
| **EpisodicMemoryStore** | Store failure lessons. Retrieve before next iteration. Read-only in decision context. | Reflexion | ObservabilityStore + CheckpointStore | **New** — no B1 equivalent for agent-internal learning |

### B1 Element Mappings

| B1 Element | ADD Round 2 Extension | Pattern |
|---|---|---|
| AI Interpret | → ThoughtHandler + ToolDispatcher + Observation loop | ReAct |
| Parse JSON | → Critic input (structural validation) | Reflection |
| Conflict Checker | → Critic gate (plan type agreement) | Reflection |
| ObservabilityStore | → EpisodicMemoryStore (failure lessons) | Reflexion |
| CheckpointStore | → Memory persistence (survives restart) | Reflexion |
| Policy Core | → Final authority boundary — all patterns converge here | All |

### New Invariants

| Invariant | Statement | Enforcing Component |
|---|---|---|
| `INV-006` | Critic structurally independent from Actor | Permission (separate critic role) + Hook (gate after output) |
| `INV-007` | Memory retrieval path blocked from decision path | Permission (memory path blocked) + MCP Task (durable handle) |

Full entries: `vhis/docs2/architecture/invariants.md`

### Composition Interface Contract

How data flows between patterns in B2. Each arrow is a contract the coding agent must obey.

| From | To | Contract |
|---|---|---|
| ReAct Observation | Reflection Proposal | Observation MUST contain structured `{action, amount}`. ThoughtHandler writes; Parse JSON reads. |
| Reflection Critic (pass) | Policy Core | Critic MUST return `{pass: true}` before `enforce_business_limits` executes. Hook enforces: no bypass. |
| Policy Core decision | Reflexion Evaluator | Decision MUST include `{action, amount, plan_type, review_flag}`. ObservabilityStore captures; Evaluator reads. |
| EpisodicMemoryStore | ReAct ThoughtHandler | `retrieve()` returns `[{lesson, context, ...}]`. Skill injects as read-only context. Permission gate enforces INV-007: MUST NOT write to decision variables. |

Coding agent must implement these interface contracts exactly. Violation → pattern composition rule breaks → re-open ADR-004.

---

## Decisions

### 1. Single Bounded Agent as Default

| Element | Specification |
|---|---|
| Default | One agent with tightly scoped task and explicit boundaries |
| Boundaries | Agent defines what it CAN do and CANNOT do |
| Split trigger | Context overflow, tool confusion (>15 tools), sequential bottleneck, isolation requirement |
| Justification | Multi-agent is a cost, not a benefit. Every added agent multiplies coordination overhead, token consumption, and failure surface |

| Constraint | Enforced By | Operates Through |
|---|---|---|
| Agent SHALL be single bounded planner. Multi-agent only on measured need with measurement evidence. | Tool Contract (bounded task template binds scope) + Permission (multi-agent roles require explicit authorization) | All B1 elements — `process()` is sole entry point |

**Fit criterion:**
```
Agent count == 1
OR (count > 1 AND justification exists
    AND justification cites one of {context_overflow, tool_confusion,
        sequential_bottleneck, isolation}
    AND measurement_evidence is attached)
```

**Immutability:**

| CAN modify | CANNOT modify |
|---|---|
| Task scope, tool selection, prompt content | Add agents without measured-need evidence. Split without citing one of four triggers. |

---

### 2. ReAct: Thought → Action → Observation → Updated Thought

| Element | Specification |
|---|---|
| Purpose | Discover through tool interaction. Interleave reasoning and action — not "think everything, then act once." |
| Operates through | B1 AI Interpret — the agent reasons by calling tools (extract_claim_amount, plan_limit) |
| Inherited constraint | `NFR-001`: every Observation passes through Policy Core before becoming a decision |

| Constraint | Enforced By |
|---|---|
| Agent SHALL interleave reasoning and action. Every tool call preceded by Thought, followed by Observation. | Tool Contract (binds tool calls — enforces Thought→Action→Observation sequence) + Skill (injects reasoning guidance into context before first Thought) |

**Fit criterion:**
```
FOR every agent turn where a tool is called:
  EXISTS "Thought" step BEFORE the tool call
  AND EXISTS "Observation" step AFTER tool returns
  AND the next step is either END or an Updated Thought
  AND no two tool calls occur without an intervening Thought
  AND Skill guidance loaded before first Thought
```

**Immutability:**

| CAN modify | CANNOT modify |
|---|---|
| Tool implementations (what tools do), tool selection logic, step delays, Skill content | Loop structure (Thought→Action→Observation→repeat). Requirement that every Action follows a Thought. Requirement that every Action produces an Observation. |

---

### 3. Reflection: Proposal → Critic → Accept/Revise

| Element | Specification |
|---|---|
| Purpose | Verify output quality through structurally separate critique. Not self-review — the critic must be independent. |
| Operates through | B1 Parse JSON + Conflict Checker — structural validation gates act as independent Critic |
| Inherited constraint | `INV-002`: malformed output → fail-closed (REVIEW) |

| Constraint | Enforced By |
|---|---|
| Critic MUST be structurally independent from Actor. No output exits without passing Critic gate. | Permission (separate critic role — cannot be same instance as Actor) + Hook (triggers critic gate after every output — no bypass) |

**Fit criterion:**
```
FOR every output that passes through Reflection:
  EXISTS a Critic structurally independent from Actor
  AND Critic receives Proposal as input
  AND Critic returns {pass: bool, feedback: string}
  AND if pass=false: Actor receives feedback AND re-enters loop
  AND if pass=true: output exits the loop
  AND Critic ≠ Actor (different model instance or different code path)
  AND no output exits the reflection loop without passing a Critic
  AND Hook fires before accept — no output bypasses critic gate
```

**Immutability:**

| CAN modify | CANNOT modify |
|---|---|
| Critic criteria (thresholds, checks), revision rounds, feedback format, Hook trigger conditions | Critic–Actor independence (`INV-006`). Critic runs BEFORE accept. Hook must fire on every output. |

---

### 4. Reflexion: Actor → Evaluator → Memory → Actor

| Element | Specification |
|---|---|
| Purpose | Learn from past mistakes through episodic memory. Store what failed. Retrieve in later iterations. |
| Operates through | B1 ObservabilityStore + CheckpointStore — ObservabilityStore captures failures; CheckpointStore persists state |
| Inherited constraint | `GOV-001`: traceable decisions — memory entries carry provenance |

| Constraint | Enforced By |
|---|---|
| Episodic memory SHALL store failure lessons. Retrieval MUST NOT influence decision path. | Skill (lesson injection into context — advisory only) + MCP Task (memory handle — survives restart) + Permission (memory path blocked from decision path — `INV-007`) |

**Fit criterion:**
```
FOR every iteration where Evaluator returns failure:
  EXISTS a Memory entry written with {lesson, iteration, timestamp}
  AND on the next iteration: Actor retrieves relevant Memory entries
  AND Memory is stored persistently (survives process restart)
  AND Memory retrieval path is separate from decision path
  AND Permission gate enforces INV-007: memory read-only in decision context
```

**Immutability:**

| CAN modify | CANNOT modify |
|---|---|
| Storage backend (file, DB, vector store), retrieval strategy (keyword, embedding, recency), pruning policy (TTL, relevance) | Memory persistence across iterations. Memory retrieval path must not write to decision path. Lessons must be stored on failure, retrieved on next run. |

---

## Composition Rules

Patterns compose to satisfy multiple ASRs simultaneously.

| Pattern Pair | Composition Rule |
|---|---|
| ReAct + Reflection | Every ReAct cycle that produces a final output MUST pass through Reflection's Critic before exit |
| ReAct + Reflexion | Every ReAct cycle failure MUST write to Memory; every new ReAct cycle MUST check Memory first |
| Reflection + Reflexion | Critic failure lessons MUST be stored in Memory; Actor MUST retrieve before next proposal |

| Pattern | Composes With | Addresses ASR |
|---|---|---|
| ReAct | Tool Contract + Skill | `GOV-001` — traceable decision provenance |
| Reflexion | Skill + MCP Task + Permission (memory path blocked) | `INV-003` — agent learns not to repeat safety violations |
| Reflection | Permission + Hook | `NFR-001` (no AI bypass), `INV-006` (Critic–Actor independence) |

**Immutability for all compositions:**
- CAN modify: which pattern activates when, ordering of pattern activation
- CANNOT modify: structural independence of Critic from Actor, separation of Memory from Decision path

---

## New Invariants Created

| Invariant | Statement | Enforcing Component |
|---|---|---|
| `INV-006` | Critic shall be structurally independent from Actor — same model instance or same code path shall not self-critique | Permission (separate critic role) + Hook (gate after output) |
| `INV-007` | Episodic memory retrieval path shall not influence or override the decision path | Permission (memory path blocked from decision path) |

Full entries: `vhis/docs2/architecture/invariants.md`

---

## B1 Element Mappings

| Pattern | B1 Element | Inherited Constraint |
|---|---|---|
| ReAct | AI Interpret | `NFR-001`: every Observation passes through Policy Core |
| Reflection | Parse JSON + Conflict Checker | `INV-002`: fail-closed on malformed output |
| Reflexion | ObservabilityStore + CheckpointStore | `GOV-001`: traceable decisions |

---

## Consequences

| Easier | Harder |
|---|---|
| Every pattern has a measurable fit criterion — verification is automated, not opinion-based | Agent implementation must produce execution traces for verification |
| Immutability boundaries tell the coding agent exactly what NOT to modify | Pattern composition adds complexity: each pair has its own fit criterion |
| Framework (LangGraph) abstracts pattern plumbing — fit criteria test the behavior, not the code | Reflexion requires persistent memory store; Reflection requires separate Critic instance |
| All constraints anchored to B1 elements — coding agent knows which code to modify and which to protect | EpisodicMemoryStore is a new component with no B1 baseline implementation |

---

## Re-Open Triggers

| Trigger | Threshold |
|---|---|
| Any pattern fit criterion fails verification | Replay evidence → re-open ADR |
| New ASR requires pattern not authorized here | File ADR-N+1 evaluating pattern addition |
| Pattern composition fails to satisfy ASR | Replay evidence → re-open |
| Framework change | Re-validate all fit criteria against new framework |
| B1 element constraint changes (e.g., `NFR-001` redefined) | Re-validate pattern constraints that inherit from changed B1 constraint |