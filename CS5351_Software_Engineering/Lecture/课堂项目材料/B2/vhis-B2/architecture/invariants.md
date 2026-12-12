# Invariant Register — Agent Engineering (ADD Round 2)

> **Purpose**: New invariants created during ADD Round 2 — SA.6 Agent Engineering. These extend the B1 Invariant Register (`vhis/docs/architecture/invariants.md`) with constraints on the agent's internal reasoning structure.
> **Created**: 2026-07-19
> **Source**: SA.6 slides (SA-06-04B, SA-06-09C, SA-06-09D, SA-06-10)
> **Built on**: ADR-001 (Guarded Hybrid), B1 Invariant Register

---

## INV-006: Critic Structurally Independent from Actor

| Field | Value |
|---|---|
| **Statement** | The Critic component shall be structurally independent from the Actor component. Same model instance or same code path shall not self-critique. |
| **Source Requirement** | SA.6 Agent Engineering — Reflection pattern. Derived from `INV-004` (path separation principle) applied to agent-internal reasoning. |
| **Enforcing Component** | Permission (separate critic role) + Hook (triggers critic gate after every output). No output exits the Reflection loop without passing a structurally independent Critic. |
| **Verification Method** | Submit 10 proposals with intentional errors. Assert: Critic and Actor are different instances (`id()` or process boundary). Assert: every failing proposal returns `pass=false` with specific feedback. Assert: Actor receives feedback and produces revised proposal. |
| **Fallback if Violated** | Block output from exiting the loop. Route to human REVIEW. Log structural violation. |

**Connections**:
- B1 invariant: `INV-004` (explanation path ≠ decision path) — same separation principle, applied inside the agent
- SA slides: SA-06-08, SA-06-09C, SA-06-09D, SA-06-10
- ADR: ADR-004 (Agent Engineering Patterns) — Reflection §2b

---

## INV-007: Memory Retrieval Path Blocked from Decision Path

| Field | Value |
|---|---|
| **Statement** | The episodic memory retrieval path shall not influence or override the decision path. Memory is advisory context; the decision path remains authoritative. |
| **Source Requirement** | SA.6 Agent Engineering — Reflexion pattern. Derived from `INV-004` (path separation principle) applied to memory retrieval. |
| **Enforcing Component** | Permission (memory path blocked from decision path — cannot write to decision variables). Skill (lesson injection into context, not into decision logic). MCP Task (memory handle — stateful, survives restart). |
| **Verification Method** | Run agent. Trigger failure on iteration 2. Assert: Memory entry exists with failure lesson. Run iteration 3. Assert: Memory entry retrieved BEFORE Actor produces output. Assert: Memory retrieval does not write to or override decision variables. Assert: Memory persists across process restart. |
| **Fallback if Violated** | If memory path writes to decision path → block the write. Route claim to REVIEW. Log violation. |

**Connections**:
- B1 invariant: `INV-004` (explanation path ≠ decision path) — same separation principle
- B1 elements: ObservabilityStore, CheckpointStore — extended by EpisodicMemoryStore
- SA slides: SA-06-07, SA-06-09C, SA-06-09D, SA-06-10
- ADR: ADR-004 (Agent Engineering Patterns) — Reflexion §2c

---

## Relationship to B1 Invariant Register

| B1 Invariant | Agent Engineering Extension |
|---|---|
| `INV-004` (explanation path ≠ decision path) | → `INV-006` (Critic ≠ Actor inside agent) + `INV-007` (memory path ≠ decision path inside agent) |

Agent Engineering applies the same structural separation principle to the agent's internal reasoning that B1 applied at the architecture level. These new invariants are consumed by the coding agent as part of the ADR-004 constraint set.