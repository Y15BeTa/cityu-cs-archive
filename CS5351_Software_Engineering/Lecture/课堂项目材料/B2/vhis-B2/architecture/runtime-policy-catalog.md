# Runtime Policy Catalog — Agent Engineering (ADD Round 2)

> **Purpose**: Failure playbook for agent-internal pattern execution. Extends B1 Runtime Policy Catalog (`vhis/docs/architecture/runtime-policy-catalog.md`).
> **Created**: 2026-07-19
> **Source**: ADR-004, SA.6 slides (SA-06-13, SA-06-14)

---

## Pattern-Level Failure Modes

### RP-010: ReAct Fit Criterion Violation

| Field | Value |
|---|---|
| **Trigger** | Agent executes two tool calls without intervening Thought. Or Thought→Action→Observation cycle incomplete. Or Skill guidance not loaded before first Thought. |
| **System Action** | Halt agent execution. Log violation with trace evidence (which turn, which tool call). |
| **Evidence Captured** | Execution trace showing missing Thought or Observation. `ObservabilityStore.log_interaction(phase="react_violation")`. |
| **Decision** | Route claim to REVIEW. Do not retry — structural violation indicates code defect. |
| **Escalation** | If >1 violation in 100 claims → re-open ADR-004. Pattern implementation is non-conformant. |

### RP-011: Reflection Critic Independence Violation

| Field | Value |
|---|---|
| **Trigger** | Critic and Actor are same model instance (`id(actor) == id(critic)`). Or Hook fails to fire — output exits without passing Critic gate. |
| **System Action** | Block output. Log Critic–Actor instance IDs. Route claim to REVIEW. |
| **Evidence Captured** | Instance ID comparison. `ObservabilityStore.log_interaction(phase="reflection_violation")`. |
| **Decision** | INV-006 violated. Do not accept output. Halt Reflection loop. |
| **Escalation** | Any occurrence → re-open ADR-004. INV-006 is non-negotiable. |

### RP-012: Reflexion Memory Path Violation

| Field | Value |
|---|---|
| **Trigger** | EpisodicMemoryStore.retrieve() writes to decision variables. Or memory retrieval blocks decision output (latency > 50ms). |
| **System Action** | Permission gate blocks write. Log violation with memory entry ID and decision variable name. Route claim to REVIEW. |
| **Evidence Captured** | Write attempt trace. `ObservabilityStore.log_interaction(phase="reflexion_violation")`. |
| **Decision** | INV-007 violated. Do not accept memory-influenced decision. |
| **Escalation** | Any write attempt → re-open ADR-004. Pattern composition rule broken. |

### RP-013: Single-Agent Default Violation

| Field | Value |
|---|---|
| **Trigger** | Agent count > 1 without justification document. No measurement evidence attached. Split trigger not cited. |
| **System Action** | Block deployment. Reject multi-agent configuration. |
| **Evidence Captured** | Deployment manifest showing agent count > 1 without justification. |
| **Decision** | Halt deployment. Require justification document citing one of four triggers + measurement evidence. |
| **Escalation** | Any occurrence → re-open ADR-004. Multi-agent deployment without evidence is a governance violation. |

### RP-014: Composition Rule Violation

| Field | Value |
|---|---|
| **Trigger** | ReAct produces final output that skips Reflection Critic. Or ReAct failure not written to Memory. Or Memory retrieval skipped before next ReAct cycle. |
| **System Action** | Pattern composition monitor detects skipped gate. Log which composition rule was violated. |
| **Evidence Captured** | Execution trace showing missing gate transition. `ObservabilityStore.log_interaction(phase="composition_violation")`. |
| **Decision** | Halt pipeline. Route claim to REVIEW. |
| **Escalation** | Any occurrence → re-open ADR-004. Composition rules are mandatory. |

---

## Mechanism-Level Failure Playbook

| Mechanism | Failure Mode | Response |
|---|---|---|
| **Skill** | Skill content not loaded or agent ignores Skill | ReAct: halt, REVIEW. Reflexion: skip memory retrieval, REVIEW. Log `skill_bypass_count`. |
| **Permission** | Critic role not enforced, memory path write not blocked | Block output, log violation, REVIEW. Re-open ADR-004. |
| **Hook** | Hook fails to fire before accept | Block output, log, REVIEW. INV-006 violated. |
| **Tool Contract** | Tool call without Thought/Observation pair | Halt agent, log trace, REVIEW. |
| **MCP Task** | Memory handle lost, cannot persist/retrieve | Fall back to in-memory only. Log degradation. REVIEW with degraded confidence. |

---

## Connection to Other Artifacts

| Artifact | Connection |
|---|---|
| **ADR-004** | All failure modes correspond to ADR-004 fit criteria and immutability boundaries |
| **Invariant Register (docs2)** | INV-006 (RP-011), INV-007 (RP-012) |
| **Trace Matrix (docs2)** | Each RP corresponds to a trace row — enforcement point documented |
| **B1 Runtime Policy Catalog** | B1 policies (RP-001 through RP-009) remain for B1 pipeline; these are new agent-internal policies |