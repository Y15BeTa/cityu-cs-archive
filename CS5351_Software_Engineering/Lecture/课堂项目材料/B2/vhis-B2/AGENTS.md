# VHIS — B2 Build (Agent Engineering)

## Build Target

Build B2 agent modules in `vhis/B3/src/` on top of B1 baseline (`vhis/B1/src/` immutable). B2 adds structured reasoning loops: ReAct, Reflection, Reflexion. No separate `vhis/B2/` directory exists — B2 modules live in `vhis/B3/src/` alongside the B3 harness when B3 is built.

## Architecture Artifacts — Reading Order

Read before generating any code. B2 builds on B1 — B1 artifacts are prerequisites.

### B1 Artifacts (prerequisite — B1/src/ is IMMUTABLE)

| Artifact | Path |
|---|---|
| ADR-001 | `vhis/docs/architecture/adr/001-guarded-hybrid.md` |
| Invariants INV-001..INV-005 | `vhis/docs/architecture/invariants.md` |
| Trace Matrix | `vhis/docs/architecture/trace-matrix.md` |
| Element Inventory | `vhis/docs/architecture/b1-element-inventory.md` |
| Permission Model | `vhis/docs/architecture/permission-model.md` |
| Memory Design | `vhis/docs/architecture/memory-design.md` |

### B2 Artifacts (this build)

| Artifact | Path | Content |
|---|---|---|
| ADR-004 | `vhis/docs2/architecture/adr/004-agent-engineering-patterns.md` | 4 patterns: ReAct, Reflection, Reflexion, Multi-Agent — with fit criteria and immutability |
| Architecture Blueprint | `vhis/docs2/architecture/architecture-blueprint.md` | B2 module layout, authority boundaries, composition contracts |
| Invariants INV-006, INV-007 | `vhis/docs2/architecture/invariants.md` | Critic–Actor independence (INV-006), memory path blocked from decision path (INV-007) |
| Trace Matrix | `vhis/docs2/architecture/trace-matrix.md` | B2 trace rows — REQ → B2 agent component → test → monitor |
| Memory Design | `vhis/docs2/architecture/memory-design.md` | EpisodicMemoryStore interface and constraints |
| Runtime Policies | `vhis/docs2/architecture/runtime-policy-catalog.md` | RP-010 through RP-014 |

## Code Baseline

| Path | Rule |
|---|---|
| `vhis/B1/src/` | **IMMUTABLE**. Never modify. B1 is complete. |
| `vhis/B3/src/` | **NEW — write B2 agent modules here.** Future B3 harness will extend them. |

## Module Organization — B2 Agent Modules in vhis/B3/src/

| Module | Class | Pattern | ADR-004 Reference | Imports From | Description |
|---|---|---|---|---|---|
| `thought_handler.py` | `ThoughtHandler` | ReAct | §2 | B1 `vhis_lab_student.SafeAiAdjudicator` | Structured reasoning: Thought → Action → Observation cycle. Calls B1 pipeline through SafeAiAdjudicator. |
| `tool_dispatcher.py` | `ToolDispatcher` | ReAct | §2 | B1 `extract_claim_amount`, `plan_limit` from `vhis_lab_student`/`policy_core` | Routes actions to tools. Validates tool availability. Unknown tool → fail-closed (REVIEW). |
| `critic.py` | `Critic` | Reflection | §3 | B1 `enforce_business_limits` from `policy_core` | Evaluates candidate output against criteria. Returns `{passed, score, reason}`. Structurally independent from Actor (INV-006). |
| `episodic_memory_store.py` | `EpisodicMemoryStore` | Reflexion | §4 | B1 `ObservabilityStore` from `vhis_lab_student` | Store failure episodes. Retrieve relevant lessons on similar tasks. Read-only from decision path (INV-007). |

## Integration Contracts — Wiring Inside vhis/B3/src/

Data flows between B2 agent modules:

| Caller | Callee | At What Point | Contract |
|---|---|---|---|
| `ThoughtHandler.generate()` | `SafeAiAdjudicator.process()` | Decision pipeline | AI suggests → code decides. ThoughtHandler wraps, never bypasses. |
| `ThoughtHandler.generate()` | `ToolDispatcher.call(tool_name, params)` | Tool invocation | Validates tool exists. Unknown tool → REVIEW. |
| `ThoughtHandler.generate()` | `Critic.evaluate(candidate)` | After producing candidate | Returns `{passed, score, reason}`. Critic is different instance from Actor. |
| `ThoughtHandler.generate()` | `EpisodicMemoryStore.retrieve(task)` | Before producing candidate | Retrieves lessons. Write is blocked from decision path. |
| `Critic.evaluate()` → fail | `EpisodicMemoryStore.store(episode)` | On failure | Stores failure episode for future retrieval. |

## Key Constraints

| Constraint | Source |
|---|---|
| B1 pipeline unchanged — B2 wraps, never modifies | ADR-004 |
| Critic structurally independent from Actor (different instances) | INV-006 |
| EpisodicMemory retrieval must not write to decision variables | INV-007 |
| Unknown tool → REVIEW (fail-closed) | ReAct pattern |
| Critic P0 failures (authority boundary, invariant violation) → ESCALATE immediately | Reflection pattern |
| Max reasoning turns bounded (default 10) | ReAct pattern |
| All B1 invariants (INV-001..INV-005) still enforced | B1 Immutable |

## Authority Boundaries

- `SafeAiAdjudicator.enforce_business_limits()` remains final authority. B2 modules wrap it, never bypass it.
- Critic evaluates but never overrides — its output is advisory.
- EpisodicMemoryStore is read-only for decision path. Memory writes are for learning, not for decision.
- ThoughtHandler orchestrates the loop but does not change B1 pipeline order.

## Verification Requirements

### Before submitting code:

1. All B1 tests pass (regression): `pytest vhis/B1/tests/ -m offline -q`
2. B2 agent tests pass: tests in `vhis/B3/tests/` for thought_handler, tool_dispatcher, critic, episodic_memory_store
3. INV-006: Critic and Actor are different instances (`id()` or class boundary). Submit 10 proposals with intentional errors — every failing proposal returns `pass=false`.
4. INV-007: Memory retrieval output does not appear in decision variables. Run agent, trigger failure on iteration 2, verify iteration 3 retrieves lesson but decision path unchanged.
5. Every module docstring references its ADR-004 section and invariant.
6. No file in `vhis/B1/src/` modified.
7. Every module in `vhis/B3/src/` imports cleanly.

### Invariant test expectations:

| Invariant | Type | Expected |
|---|---|---|
| INV-001..INV-005 | B1 | Pass (B1 immutable, regression) |
| INV-006 | B2 | PASS — Critic ≠ Actor (different instances), every failing proposal detected |
| INV-007 | B2 | PASS — Memory path does not write to decision variables |

### Test layout:
- B2 agent tests in `vhis/B3/tests/`: `test_thought_handler.py`, `test_tool_dispatcher.py`, `test_critic.py`, `test_episodic_memory_store.py`
- B2 invariant tests in `vhis/B3/tests/test_invariant_failure.py` (INV-006, INV-007)
- All B1 tests run as regression gate

## Default Build Command

```bash
pytest vhis/B1/tests/ -m offline -q && pytest vhis/B3/tests/ -q
```

All tests must pass. Zero failures. B1 immutable, B2 modules complete.