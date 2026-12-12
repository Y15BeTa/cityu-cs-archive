# Architecture Option Ledger — Agent Engineering (ADD Round 2)

> **Purpose**: Document rejected alternatives from ADD Round 2 — patterns considered but not selected, and conditions for reconsideration.
> **Created**: 2026-07-19
> **Source**: ADR-004, SA.6 slides (SA-06-03)

---

## Rejected Alternatives

### Option 1: Single Pattern Only (ReAct Alone)

| Field | Value |
|---|---|
| **Summary** | Use only ReAct (Thought→Action→Observation) for all agent reasoning. No separate Critic, no episodic memory. |
| **Strengths** | Lowest complexity. Single loop to implement, test, and maintain. No new invariants needed. |
| **Risks** | No verification of output quality — agent may produce incorrect decisions without detection. No learning from past mistakes — repeated failures on similar claims. B1 already provides structural gates (Parse JSON, Conflict Checker) but no semantic quality check. |
| **Why Rejected** | Fails to address INV-003 (agent learns from mistakes) and the new ASR for output verification. Single-loop agent would silently repeat errors. |
| **Conditions for Reconsideration** | If future evaluation shows that B1's structural gates alone are sufficient for output quality (unlikely — Parse JSON checks format, not correctness). Not recommended. |

### Option 2: Plan-and-Execute Instead of ReAct

| Field | Value |
|---|---|
| **Summary** | Replace ReAct with Plan-and-Execute: agent plans all steps upfront, then executes sequentially. No interleaved reasoning. |
| **Strengths** | Predictable token usage. Plan is inspectable before execution. Suitable for constrained, well-understood domains. |
| **Risks** | No adaptation to tool results during execution. If `extract_claim_amount` returns unexpected value, agent cannot adjust reasoning — must follow pre-planned path. Violates GOV-001 (trace needs to show WHY decisions changed based on evidence). |
| **Why Rejected** | VHIS claim adjudication requires interleaved reasoning: agent must observe tool results (amount, plan type) and update its thinking before deciding. Plan-and-Execute is too rigid. |
| **Conditions for Reconsideration** | If claim processing becomes fully deterministic (no AI model, pure rules engine) — Plan-and-Execute may suffice. Not applicable while AI Interpret is advisory. |

### Option 3: Single-Agent with All Three Patterns Inline (No Structural Separation)

| Field | Value |
|---|---|
| **Summary** | Implement ReAct, Reflection, and Reflexion as inline code within a single agent class — no separate Critic instance, no separate Memory store. |
| **Strengths** | Simpler implementation. Fewer moving parts. Lower coordination overhead. |
| **Risks** | Critic is same model instance as Actor — violates INV-006 (no structural independence). Memory is ephemeral (in-process) — violates INV-007 persistence requirement. Same agent both produces and critiques its own output → self-critique, not Reflection. |
| **Why Rejected** | Violates two invariants (INV-006, INV-007). Pattern names would be used but architectural constraints would not be met — pattern names without pattern structure is not architecture. |
| **Conditions for Reconsideration** | None for production. May be acceptable for prototyping where invariants are not enforced. |

---

## Selected (All Three Patterns)

All three patterns (ReAct, Reflection, Reflexion) selected simultaneously because:
1. Each addresses a different architectural driver (GOV-001, INV-003, new ASRs)
2. They compose without conflict — ReAct feeds Reflection, Reflection feeds Reflexion
3. B1 elements already provide structural gates that map naturally to Critic and Memory roles
4. Single-agent default constrains when multi-agent is justified; patterns remain within single-agent scope

---

## Connection to Other Artifacts

| Artifact | Connection |
|---|---|
| **ADR-004** | Records the decision to authorize all three patterns |
| **Invariant Register (docs2)** | INV-006, INV-007 — created because we chose Reflection and Reflexion with structural separation |
| **Risk List (docs2)** | Risks of single-pattern and inline alternatives documented here |