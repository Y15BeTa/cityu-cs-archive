# VHIS Architecture — Evolved Artifacts (docs2)

> **Status:** ADD Round 2 complete. CORE artifacts produced for SA.6 Agent Engineering.

## Purpose

`vhis/docs/` contains the baseline lab artifacts students start with (B1 — Guarded Hybrid + Conflict Checker). `vhis/docs2/` contains artifacts produced AS WE TEACH — the ADRs, blueprints, and specifications that emerge from applying architectural concepts to VHIS.

This separation ensures:
- Lab artifacts (`docs/`) remain stable and reproducible for all cohorts
- Evolved artifacts (`docs2/`) show the architecture as it grows across the semester
- Students see the progression: baseline → Agent Engineering constraints → Harness Engineering constraints → future modules

## Architecture Evolution

```
B1 (ADR-001)                    ADD Round 2 (ADR-004)              ADD Round 3 (ADR-005, future)
────────────────────────────────────────────────────────────────────────────────────────────
Sanitize                        Unchanged                          WAL wraps every tool call
AI Interpret         ──────►    ReAct loop (Thought→Action→Obs)    Retry + Circuit Breaker
Parse JSON           ──────►    Reflection Critic input            Idempotency key
Conflict Checker     ──────►    Reflection Critic gate             Atomic Write
Policy Core          ──────►    Final authority boundary           Canary + Rollback
ObservabilityStore   ──────►    EpisodicMemoryStore (Reflexion)    Context Assembly
CheckpointStore      ──────►    Memory persistence (Reflexion)     Compaction
```

## Contents — ADD Round 2 (SA.6)

### CORE Artifacts

| File | What It Answers | Status |
|---|---|---|
| `architecture/adr/004-agent-engineering-patterns.md` | What agent patterns did we choose and why? | **Active** — 4 constraints, fit criteria, immutability, B1 mappings, architecture diagram |
| `architecture/invariants.md` | What new invariants must the agent obey? | **Active** — INV-006 (Critic–Actor independence), INV-007 (memory path blocked) |
| `architecture/trace-matrix.md` | Where is each agent constraint enforced? | **Active** — 4 constraint rows + mechanism mapping |
| `architecture/memory-design.md` | How does EpisodicMemoryStore work? | **Active** — extends B1 ObservabilityStore + CheckpointStore |
| `architecture/architecture-blueprint.md` | What is the agent-internal structure? | **Active** — agent roles, authority boundaries, task templates |

### Optional Artifacts

| File | What It Answers | Status |
|---|---|---|
| `architecture/option-ledger.md` | What patterns were considered but rejected? | **Active** — 3 rejected alternatives with conditions |
| `architecture/risk-list.md` | What assumptions could become defects? | **Active** — 4 risks (Skill, Critic isolation, memory scaling, single-agent adequacy) |
| `architecture/runtime-policy-catalog.md` | What happens when pattern constraints fail? | **Active** — 5 failure modes (RP-010 through RP-014) |

### Deprecated

| File | Status |
|---|---|
| `architecture/adr/005-harness-engineering.md` | **OBSOLETE** — to be rewritten during SA.13 Harness Engineering module |

## Reading Order

1. Start: `architecture/adr/004-agent-engineering-patterns.md` — understand the chosen agent patterns
2. Constraints: `architecture/invariants.md` — know what must never break inside the agent
3. Trace: `architecture/trace-matrix.md` — see where each constraint is enforced
4. Memory: `architecture/memory-design.md` — understand how the agent learns
5. Structure: `architecture/architecture-blueprint.md` — the master constraint document for agent internals
6. Context: `architecture/option-ledger.md`, `architecture/risk-list.md` — why these patterns
7. Operation: `architecture/runtime-policy-catalog.md` — failure playbook for agent patterns

## Dependency Chain

```
ADR-001 (Guarded Hybrid) — chose Candidate B1
    ↓
ADR-004 (Agent Patterns) — constrains HOW the agent operates internally
    ↓
ADR-005 (Harness Mechanisms) — constrains HOW the harness protects the agent (future)
    ↓
ADR-00N (Future modules) — TBD
```