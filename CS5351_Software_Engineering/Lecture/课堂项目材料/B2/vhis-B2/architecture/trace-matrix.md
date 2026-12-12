# Trace Matrix — Agent Engineering (ADD Round 2)

> **Purpose**: New traceability rows for ADD Round 2 — SA.6 Agent Engineering. Extends B1 Trace Matrix (`vhis/docs/architecture/trace-matrix.md`) with agent-internal enforcement points.
> **Created**: 2026-07-19
> **Source**: ADR-004, SA.6 slides (SA-06-03, SA-06-13, SA-06-14, SA-06-15)

---

## New Invariants — Agent Engineering

| REQ ID | Type | Status | Architectural Consequence | Enforcing Component | Test / Evidence | Runtime Monitor |
|---|---|---|---|---|---|---|
| **INV-006** | invariant | design | Critic structurally independent from Actor — same model instance or same code path shall not self-critique | Permission (separate critic role) + Hook (triggers critic gate after every output) | Fit criterion: submit 10 failing proposals → all return pass=false with feedback. Critic and Actor different instances (`id()` check). | `critic_actor_same_instance_count` — MUST be 0 |
| **INV-007** | invariant | design | Episodic memory retrieval path shall not influence or override the decision path | Permission (memory path blocked from decision path). Skill (lesson injection into context only — advisory). MCP Task (memory handle). | Fit criterion: trigger failure → memory entry written. Next iteration: memory retrieved BEFORE output. Assert: memory does not write to decision variables. Memory persists across restart. | `memory_decision_path_violation_count` — MUST be 0 |

---

## Pattern Constraint Traceability

| Constraint | Source Pattern | B1 Element | Enforced By | Verification |
|---|---|---|---|---|
| Agent SHALL interleave reasoning and action. Every tool call preceded by Thought, followed by Observation. | ReAct | AI Interpret → Policy Core | Tool Contract (binds calls) + Skill (injects guidance) | Replay 10 claims. Parse trace. Assert: every tool call has preceding Thought and following Observation. No two calls without intervening Thought. |
| Critic MUST be structurally independent from Actor. No output exits without passing Critic gate. | Reflection | Parse JSON + Conflict Checker | Permission (critic role) + Hook (gate after output) | Submit 10 failing proposals. Assert: `pass=false` with feedback. Critic ≠ Actor instance. Hook fires before accept. |
| Episodic memory SHALL store failure lessons. Retrieval MUST NOT influence decision path. | Reflexion | ObservabilityStore + CheckpointStore | Skill (lesson injection) + MCP Task (memory handle) + Permission (memory blocked) | Trigger failure on iteration 2. Assert: memory entry exists. Iteration 3: memory retrieved before output. Assert: memory does not write to decision path. Memory persists across restart. |
| Agent SHALL be single bounded planner. Multi-agent only on measured need with evidence. | Single-Agent Default | All B1 elements | Tool Contract (bounded task template) + Permission (multi-agent roles require authorization) | Agent count == 1 OR justification exists AND cites one of four triggers AND measurement evidence attached. |

---

## Mechanism → Pattern Mapping

From SA-06-15 (Patterns Compose Mechanisms):

| Mechanism | Used By (Pattern) | Addresses ASR |
|---|---|---|
| Tool Contract | ReAct, Single-Agent Default | GOV-001 |
| Skill | ReAct (reasoning guidance), Reflexion (lesson injection) | GOV-001, INV-003 |
| Permission | Reflection (critic role), Reflexion (memory path block), Single-Agent Default (multi-agent authorization) | INV-006, INV-007, ARCH-001 |
| Hook | Reflection (critic gate after output) | INV-006 |
| MCP Task | Reflexion (memory handle — survives restart) | INV-003 |

---

## Enforcement Coverage Summary

| Status Group | Count | With Diagram Enforcement | Verification Defined | Verification Executed |
|---|---|---|---|---|
| **Design (not yet implemented)** | 4 | 4/4 | 4/4 | 0/4 |

Note: ADD Round 2 is design only. No agent implementation exists. All fit criteria are defined but not yet verified. Evaluation Logbook remains empty pending implementation.

---

## Connection to Other Artifacts

| Artifact | Connection |
|---|---|
| **ADR-004** | Source of all constraint entries, fit criteria, and immutability boundaries |
| **Invariant Register (docs2)** | INV-006, INV-007 — invoked by Permission enforcement |
| **B1 Trace Matrix** | B1 elements (AI Interpret, Parse JSON, Conflict Checker, ObservabilityStore, CheckpointStore) are extended by these constraints |
| **Architecture Blueprint (docs2)** | Agent-internal structure — where these enforcement points live |