# VHIS — Combined B2+B3 Build (Single Release)

## Build Target

Build B3 that includes **all B2 agent features** inside `vhis/B3/src/`. No separate `vhis/B2/` directory. Single release with one codebase: `vhis/B1/src/` (immutable) + `vhis/B3/src/` (new, contains B2+B3 logic).

B2 implements agent reasoning loops (ReAct, Reflection, Reflexion). B3 wraps them with production mechanisms (WAL, circuit breaker, context assembly, deployment gate). The combined system satisfies all invariants INV-001 through INV-011.

## Architecture Artifacts — Reading Order

Read in order before generating any code:

| Round | Directory | Contains |
|---|---|---|
| B1 baseline | `vhis/docs/` | ADR-001 (Guarded Hybrid), invariants INV-001..INV-005, trace matrix, blueprint, memory design, permission model |
| B2 patterns | `vhis/docs2/` | ADR-004 (Agent Engineering), invariants INV-006..INV-007, agent blueprint, EpisodicMemoryStore design, runtime policies RP-010..RP-014 |
| B3 harness | `vhis/docs3/` | ADR-005 (Harness Engineering), invariants INV-008..INV-011, harness blueprint, EventLog + IdempotencyCache design, runtime policies RP-015..RP-020 |

### Specific docs within each:

- `vhis/docs2/architecture/adr/004-agent-engineering-patterns.md` — 4 patterns with fit criteria and immutability boundaries
- `vhis/docs2/architecture/architecture-blueprint.md` — B2 module layout, authority boundaries, composition contracts
- `vhis/docs2/architecture/invariants.md` — INV-006, INV-007
- `vhis/docs2/architecture/memory-design.md` — EpisodicMemoryStore interface
- `vhis/docs2/architecture/runtime-policy-catalog.md` — RP-010 through RP-014
- `vhis/docs3/architecture/adr/005-harness-engineering.md` — 4 harness patterns with fit criteria
- `vhis/docs3/architecture/architecture-blueprint.md` — B3 harness layer layout
- `vhis/docs3/architecture/invariants.md` — INV-008..INV-011
- `vhis/docs3/architecture/memory-design.md` — EventLog + IdempotencyCache
- `vhis/docs3/architecture/runtime-policy-catalog.md` — RP-015 through RP-020
- `vhis/docs3/code-governance/structural-constraints.md` — module organization rules (applies to all new code)
- `vhis/docs3/code-governance/verification-constraints.md` — test requirements, regression rules
- `vhis/docs3/code-governance/mcp-tool-manifest.md` — B3 tool definitions

## Code Baseline

| Path | Rule |
|------|------|
| `vhis/B1/src/` | Immutable baseline. NEVER modify. |
| `vhis/B3/src/` | **New — all B2+B3 modules.** Write here and only here. |

`vhis/B3/src/` already has 8 harness modules (EventLog, IdempotencyCache, CircuitBreaker, RetryHandler, ContextAssembler, DeploymentGate, LeaseManager, AtomicCheckpoint). Do not delete or restructure them. Add the 4 B2 agent modules alongside them.

## Architecture Dependency Chain

```
B1 Pipeline (immutable)
    ↓
B3/src/ B2 Agent Modules: ThoughtHandler, ToolDispatcher, Critic, EpisodicMemoryStore
    ↓
B3/src/ B3 Harness Modules: EventLog, CircuitBreaker, ContextAssembler, DeploymentGate, etc.
```

B2 modules import from B1/src/. B3 harness modules import from both B1/src/ and B2 modules. All inside B3/src/. Never the reverse.

## Module Organization — All in vhis/B3/src/

### B2 Agent Modules (NEW — create each)

| Module | Class | Pattern | ADR-004 Reference | Imports From |
|--------|-------|---------|-------------------|-------------|
| `thought_handler.py` | `ThoughtHandler` | ReAct | §2 | B1 `vhis_lab_student.SafeAiAdjudicator`; calls B3 `ContextAssembler.assemble_with_budget()` |
| `tool_dispatcher.py` | `ToolDispatcher` | ReAct | §2 | B1 `extract_claim_amount`, `plan_limit` from `vhis_lab_student`/`policy_core`; calls B3 `EventLog.append()` + `LeaseManager.acquire()` |
| `critic.py` | `Critic` | Reflection | §3 | B1 `enforce_business_limits` from `policy_core` |
| `episodic_memory_store.py` | `EpisodicMemoryStore` | Reflexion | §4 | B1 `ObservabilityStore` from `vhis_lab_student` |

### B3 Harness Modules (EXIST — do not rewrite, extend as needed)

| Module | Class | ADR-005 | Wraps |
|--------|-------|---------|-------|
| `event_log.py` | `EventLog` | §1 | Wrapped by `ToolDispatcher.call()` |
| `idempotency_cache.py` | `IdempotencyCache` | §1 | Wraps `PolicyCore.enforce_business_limits()` |
| `lease_manager.py` | `LeaseManager` | §1 | Used by `ToolDispatcher` task dispatch |
| `atomic_checkpoint.py` | `AtomicCheckpoint` | §1 | Wraps `ReviewCheckpointStore` |
| `circuit_breaker.py` | `CircuitBreaker` | §2 | Wraps AI call path |
| `retry_handler.py` | `RetryHandler` | §2 | Used by `CircuitBreaker` |
| `context_assembler.py` | `ContextAssembler` | §4 | Called by `ThoughtHandler` |
| `deployment_gate.py` | `DeploymentGate` | §3 | Wraps `Critic` evaluation gate |

## Integration Contracts — Wiring Inside B3/src/

Data flows between B2 agent modules and B3 harness modules:

| Caller (B2) | Callee (B3) | At What Point | Contract |
|-------------|-------------|---------------|----------|
| `ToolDispatcher.call()` —before→ | `EventLog.append("ToolInvoked", ...)` | Every tool call | WAL write BEFORE tool execution |
| `ToolDispatcher.call()` —after→ | `EventLog.append("ToolResult", ...)` | Every tool return | WAL write AFTER tool execution |
| `ToolDispatcher.call()` —before→ | `LeaseManager.acquire(task_id, ...)` | Task dispatch | TTL lease check |
| `Critic.evaluate()` → | `PolicyCore.enforce_business_limits()` | State mutation | `IdempotencyCache.lookup()` first |
| AI call path → | `CircuitBreaker.call(fn)` | AI invocation | 3 failures → OPEN |
| `CircuitBreaker.call()` → | `RetryHandler.call_with_retry(fn)` | On transient error | Max 3 attempts |
| `ThoughtHandler.generate()` —before→ | `ContextAssembler.assemble_with_budget(layers)` | Every turn | Budget ≤2000, compact at 85% |
| `Critic` evaluation → | `DeploymentGate.evaluate_gate()` | Canary traffic | SEM1≥0.70, INV 100% |

## Traceability

Every module docstring references the ADR it implements:

- B2 agent modules: `"""Implements ADR-004 §{N} {Pattern Name}. Enforces INV-00X."""`
- B3 harness modules: `"""Implements ADR-005 §{N} {Pattern Name}. Enforces INV-00X."""`

Every function references the fit criterion it satisfies:
```python
def append(self, event_type, tool_name, params):
    """Satisfies: every tool call has WAL entry before AND after."""
```

## Authority Boundaries

- No new code bypasses `PolicyCore.enforce_business_limits()`
- Critic must be structurally independent from Actor (INV-006) — different instance
- EpisodicMemoryStore retrieval must not write to decision variables (INV-007) — read-only
- B3 harness never replaces B2 agent modules — wraps via call
- Neither B2 nor B3 modules modify B1/src/

## Verification Requirements

### Before submitting code:

1. All B1 tests pass: `pytest vhis/B1/tests/ -m offline`
2. Every fit criterion from ADR-004 has at least one test
3. Every fit criterion from ADR-005 has at least one test
4. Every new module docstring references its ADR section + invariant
5. Every function references its fit criterion
6. No file in `vhis/B1/src/` has been modified
7. Every module in `vhis/B3/src/` imports cleanly (no ImportError)

### Invariant test expectations:

| Invariant | Type | Current Status (w/ B2 stubs) | B2+B3 Combined Expected |
|-----------|------|------------------------------|------------------------|
| INV-001..INV-005 | B1 | B1 tests pass | Same (B1 immutable) |
| INV-006 | B2 | **PASS** — Critic ≠ Actor (different instances) | **PASS** |
| INV-007 | B2 | **PASS** — Memory path does not write to decision vars | **PASS** |
| INV-008..INV-011 | B3 | PASS | Same (B3 modules exist) |

### Test layout:
- Tests live in `vhis/B3/tests/` — both B2 agent tests and B3 harness tests
- One test file per module: `test_thought_handler.py`, `test_tool_dispatcher.py`, `test_critic.py`, `test_episodic_memory_store.py`, plus existing B3 test files
- `vhis/B3/tests/test_invariant_failure.py` — rewrite INV-006 and INV-007 tests to verify enforcement, not assert False
- Integration tests (B3 wrapping B2) belong in existing B3 test files

### Existing B3 Test Files

These already exist and must pass without modification:

| File | Existing Tests |
|------|---------------|
| `test_event_log.py` | 7 |
| `test_idempotency_cache.py` | 5 |
| `test_lease_manager.py` | 7 |
| `test_atomic_checkpoint.py` | 4 |
| `test_circuit_breaker.py` | 9 |
| `test_retry_handler.py` | 6 |
| `test_context_assembler.py` | 10 |
| `test_deployment_gate.py` | 10 |
| `test_invariant_failure.py` | 16 (rewrite INV-006,007) |

## Default Build Command

```bash
pytest vhis/B1/tests/ -m offline -q && pytest vhis/B3/tests/ -q
```
All tests must pass. Zero failures. B1 immutable, B3 complete.

