# Memory / State Design — VHIS Review Checkpoint

> **Purpose** (SA S57): Memory is architectural whenever workflows span time, interruption, or critique. *"What should the system still know later, and where should that knowledge live?"*

---

## Two Kinds of State

| State Type | What It Holds | Example |
|---|---|---|
| **Short-term checkpoint** | Per-claim workflow state — survives a pause or interruption | A reviewer opens a claim, reviews it, pauses. The claim must resume at the same state. |
| **Long-term durable store** | Cross-claim knowledge — survives across claims and policy versions | Policy version history. Claim audit trail for 7-year compliance. |

---

## Checkpoint / Store Table

*(Verbatim SA S57 worked example)*

| Field | Checkpoint (per-workflow) | Store (durable, cross-workflow) |
|---|---|---|
| **State contents** | `claim_id`, `plan_type`, `amount`, `raw_ai_output`, `review_status`, `escalation_deadline` | Policy version history (`policy_version_{date}`), claim-history summaries |
| **Write policy** | Checkpoint written on: over-limit detection (FR-002), reviewer action | Store written on: policy version updates, completed claim finalization |
| **Retrieval policy** | Checkpoint loaded by `state_handle` on resume. Keyed by `thread_id`. | Store queried by `policy_version` key. Used for drift detection replay. |
| **Ownership** | `ReviewCheckpointStore` owns checkpoint I/O | `ObservabilityStore` owns durable store |
| **Retention** | Until final decision + 90 days. Pruned after. | 7 years for audit compliance. |
| **Privacy constraints** | Patient-identifiable data logged only as hashed references | Store entries are pseudonymized. |
| **Forgetting** | 🟡 Ephemeral by design — deleted after retention window | 🟡 Permanent within retention window — never deleted before compliance period ends |

🟡 `[SA S57 has "Retention / forgetting" as a combined field. Split because checkpoint forgetting (ephemeral) and store forgetting (compliance-gated) are different architectural concerns]`

---

## What State Survives What

🟡 `[Synthesized from SA S57 write policy + SA S71 log_interaction phases. Event timeline not in the deck]`

| Event | Checkpoint State | Durable Store State |
|---|---|---|
| **Claim submitted** | *(none)* | *(none)* |
| **AI evaluates claim** | *(none)* | `log_interaction(phase="ai_suggest")` — raw AI output + parsed JSON |
| **Policy Core returns REVIEW** (over-limit) | Checkpoint written: `claim_id`, `plan_type`, `amount`, `raw_ai_output`, `review_status="pending"`, `escalation_deadline` | `log_interaction(phase="enforce")` — final decision, amount, limit |
| **Reviewer opens claim** | Checkpoint loaded by `thread_id` | *(no store write)* |
| **Reviewer pauses** | Checkpoint persists | *(no store write)* |
| **Reviewer resumes** | Checkpoint loaded — same state as when paused | *(no store write)* |
| **Reviewer approves/rejects** | Checkpoint updated: `review_status` | `log_interaction(phase="review")` — action, timestamp |
| **Final decision reached** | Retained 90 days, then pruned | Claim summary written to store |
| **Policy version updated** | *(no existing checkpoints affected)* | Store: `put(key="policy_version_2026.2", ...)` |

---

## Code Interfaces

```python
# CHECKPOINT: per-workflow state (SA S57)
checkpointer.save(thread_id="review-1234",
    state={"claim_id":"VHIS-1234","plan_type":"PREMIER","amount":105000.0})

# STORE: durable cross-thread knowledge (SA S57)
store.put(key="policy_version_2026.1",
    value={"premier_limit":100000.0,"standard_limit":15000.0})

# REPLAY: drift detection across model versions (SA S71)
ObservabilityStore.replay_decision(
    claim_id="VHIS-1234",
    new_model_version="deepseek-v4-pro"
)
```

---

## Design Decisions

| Decision | Rationale |
|---|---|
| Checkpoint uses claim-level state, not session-level | Reviewers can close session and resume later. State must survive session boundary. |
| Policy limits stored per-version, not mutated | Replay drift detection requires comparing old vs new policies. In-place mutation loses history. |
| Patient data hashed in checkpoint | Checkpoint is temporary and may be inspected during debugging. Hashing prevents accidental exposure. |
| ObservabilityStore owns durable store; ReviewCheckpointStore owns checkpoint store | 🟡 Single-responsibility: different write policies, retention policies, and privacy constraints — fusing them violates cohesion. |

---

## Connection to Other Artifacts

| Artifact | Connection |
|---|---|
| **ADR-001** | Decides over-limit → REVIEW + checkpoint |
| **Invariant Register** | INV-001: over-limit claim must checkpoint so reviewer has full context |
| **Trace Matrix** | FR-002 row: enforcing component = Policy Core → REVIEW + checkpoint |
| **Permission Model** | Build agent must not write to checkpoint state (patient data) |
| **Runtime Policy Catalog** | RP-006: over-limit → REVIEW + checkpoint |
