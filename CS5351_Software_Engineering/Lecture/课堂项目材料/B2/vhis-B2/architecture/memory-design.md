# Memory / State Design — Agent Engineering (ADD Round 2)

> **Purpose**: Document the EpisodicMemoryStore — a new memory component extending B1's ObservabilityStore and CheckpointStore for agent-internal learning.
> **Created**: 2026-07-19
> **Source**: ADR-004 §4 (Reflexion), SA.6 slides (SA-06-03, SA-06-06, SA-06-07)

---

## B1 Baseline

B1 provides two memory components:

| Component | What It Holds | Used For |
|---|---|---|
| **ObservabilityStore** | Per-claim interaction logs: model_version, prompt_version, raw output, parsed JSON, decision | Audit trail, drift detection, replay |
| **CheckpointStore** | Per-claim workflow state: claim_id, plan_type, amount, review_status | Pause/resume for human REVIEW |

Neither component stores *agent-internal lessons* — what the agent learned from past failures that should inform future reasoning.

---

## New Component: EpisodicMemoryStore

| Field | Value |
|---|---|
| **State contents** | `{lesson: str, iteration: int, timestamp: float, pattern: str, context: dict}` — text lessons from Reflexion failures |
| **Write policy** | Written on every Evaluator failure (ADR-004 §4). Lesson = what failed + why. Stored persistently. |
| **Retrieval policy** | Retrieved before Actor produces output on next iteration. Keyword or embedding-based retrieval. Recency-weighted. |
| **Ownership** | EpisodicMemoryStore — distinct from ObservabilityStore (trace) and CheckpointStore (review state) |
| **Retention** | Permanently pruned: max `N` entries, TTL on relevance. Oldest/least-relevant pruned first. |
| **Privacy constraints** | Lessons must not contain raw claim data. Abstracted to pattern-level ("over-limit must REVIEW" not "claim VHIS-1234 was over-limit"). |

### Interface Contract

| Interface | Responsibility | B1 Code Mapping | Constraint |
|---|---|---|---|
| `save(lesson, iteration, timestamp, pattern, context)` | Store failure lesson on every Evaluator failure. Context abstracted from raw claim data. | New — extends `ObservabilityStore.log_interaction()` | Persist across restart |
| `retrieve(query, max_results, recency_weight)` | Retrieve relevant lessons before next Actor run. Keyword/embedding-based, recency-weighted. | New — extends `CheckpointStore.load()` | `INV-007`: read-only context. MUST NOT write to decision variables. |
| `prune(max_entries, ttl_days)` | Prune oldest/least-relevant entries. Called periodically. | New | Max entries bounded |
| `clear()` | Clear all entries for testing. | New | Test-only |

### Usage Example

```python

```python
# EXTENDS: B1 ObservabilityStore — captures failure events
ObservabilityStore.log_interaction(phase="reflexion_failure",
    lesson="overlimit must route to REVIEW",
    iteration=2,
    pattern="Reflexion")

# NEW: EpisodicMemoryStore — persisted across process restart
EpisodicMemoryStore.save(
    lesson="overlimit must route to REVIEW",
    iteration=2,
    timestamp=time.time(),
    pattern="ReAct",
    context={"plan_type": "PREMIER", "amount": 350000.0}
)

# RETRIEVE: before next Actor run
lessons = EpisodicMemoryStore.retrieve(
    query="claim limit enforcement",
    max_results=3,
    recency_weight=0.7
)
```

---

## Separation from Decision Path (INV-007)

| Concern | Enforcement |
|---|---|
| Memory retrieval path ≠ decision path | Permission gate: EpisodicMemoryStore.retrieve() returns read-only context. No write-back to decision variables. |
| Memory is advisory, not authoritative | Skill injection: lessons injected into context alongside system prompts. Agent MAY consider them; MUST NOT treat as binding. |
| Memory persistence across restart | MCP Task: memory handle survives process lifecycle. Store persisted to durable backend (file, DB). |

### INV-007 Verification

```
1. Run agent. Trigger failure on iteration 2.
2. Assert: EpisodicMemoryStore entry exists with lesson.
3. Run iteration 3.
4. Assert: retrieve() called BEFORE Actor produces output.
5. Assert: retrieve() result does not write to decision variables.
6. Assert: memory persists across process restart (reload store, check entry).
```

---

## Relationship to B1 Memory Design

| Aspect | B1 (docs/architecture/memory-design.md) | ADD Round 2 (this document) |
|---|---|---|
| Checkpoint | Per-claim workflow state | Extended: Reflexion failures trigger memory write alongside checkpoint |
| Durable store | Policy version history, claim summaries | Extended: EpisodicMemoryStore adds agent-internal learning store |
| Ownership | ObservabilityStore + ReviewCheckpointStore | New: EpisodicMemoryStore — separate from both |
| Retention | Checkpoint: 90d. Store: 7yr. | Episodic: max N entries, TTL on relevance |

---

## Design Decisions

| Decision | Rationale |
|---|---|
| EpisodicMemoryStore is separate from ObservabilityStore | Single-responsibility: ObservabilityStore = audit, EpisodicMemoryStore = learning. Different write patterns, retention, privacy. |
| Lessons abstracted from raw claim data | Privacy: checkpoint stores raw data (hashed); memory stores patterns. Different sensitivity. |
| Retrieval is keyword/embedding based, not exact match | Lessons apply across similar failures, not just identical claims. Embedding search covers "over-limit" variations. |
| MCP Task for persistence handle | Memory must survive process restart. MCP Task provides durable handle independent of agent lifecycle. |

---

## Connection to Other Artifacts

| Artifact | Connection |
|---|---|
| **ADR-004** §4 | Reflexion pattern specification — write-on-failure, retrieve-before-next |
| **Invariant Register (docs2)** | INV-007: memory path blocked from decision path |
| **Trace Matrix (docs2)** | INV-007 row: enforcement via Permission + MCP Task |
| **B1 ObservabilityStore** | Extended: new phase `reflexion_failure` in log entries |
| **B1 CheckpointStore** | Co-located: failure → checkpoint (review state) + memory (agent lesson) |