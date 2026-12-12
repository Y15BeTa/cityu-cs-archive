# Risk List — Agent Engineering (ADD Round 2)

> **Purpose**: Log assumptions made during ADD Round 2 before implementation. Unspoken assumptions become hidden defects.
> **Created**: 2026-07-19
> **Source**: ADR-004, SA.6 slides

---

## Assumptions and Risks

### R-006: Skill Injection Reliability

| Field | Value |
|---|---|
| **Assumption** | Skill injection (reasoning guidance for ReAct, lesson injection for Reflexion) reliably influences agent behavior. Agent does not ignore or override Skill content. |
| **Impact if Wrong** | Agent ignores guidance → ReAct loop produces untraceable reasoning. Agent ignores lessons → repeated failures on similar claims. GOV-001 and INV-003 unsatisfied. |
| **Mitigation** | Monitor `skill_bypass_count` — count instances where agent acts contrary to Skill content. Add verification: after Skill injection, first Thought must reference Skill content. |
| **Review Trigger** | `skill_bypass_count > 0` for any pattern. Or `sem_score_below_threshold_count` increasing (agent quality degrades when Skill is ignored). |

### R-007: Critic Isolation at Code Level

| Field | Value |
|---|---|
| **Assumption** | Critic can be structurally independent from Actor at code level (different instance, different code path). Same-process isolation is sufficient for INV-006. |
| **Impact if Wrong** | Shared memory space between Actor and Critic → data leak → Critic not truly independent. INV-006 violated. Same-agent self-critique produces false confidence. |
| **Mitigation** | Enforce at code review: Actor and Critic must be different class instances, different call stacks. Runtime check: `id(actor) != id(critic)`. Consider process-level isolation if same-process proves insufficient. |
| **Review Trigger** | `critic_actor_same_instance_count > 0`. Or any instance where code review finds Actor and Critic share mutable state. |

### R-008: Memory Scaling and Decision Latency

| Field | Value |
|---|---|
| **Assumption** | EpisodicMemoryStore retrieval is fast enough that it does not introduce decision latency. Memory store size remains bounded (max N entries, TTL pruning). |
| **Impact if Wrong** | Large memory store → slow retrieval → decision delayed. Memory retrieval blocks Agent from producing output → NFR-PERF-001 violated (500ms p95). Agent skips retrieval to meet latency → INV-007 enforcement weakened. |
| **Mitigation** | Cap memory store at N entries. TTL-prune oldest entries. Benchmark retrieval latency under max load. If retrieval exceeds 50ms, trigger warning. |
| **Review Trigger** | `memory_retrieval_latency_p95 > 50ms`. Or `memory_store_size > N` (pruning not keeping up). |

### R-009: Single-Agent Adequacy for VHIS Scale

| Field | Value |
|---|---|
| **Assumption** | VHIS claim volume remains within single-agent capacity. Context window, tool count, and sequential processing are sufficient for current and projected load. |
| **Impact if Wrong** | Claim volume increases → single agent bottleneck. Context overflow → agent loses critical information. Tool confusion → incorrect tool selection. Must split to multi-agent → ADR-004 re-opened. |
| **Mitigation** | Monitor claim volume, context size, tool count. Trigger review if any approaches threshold. Single-Agent Default constraint requires measurement evidence before split. |
| **Review Trigger** | Any of four split triggers fires: context overflow, tool count >15, sequential bottleneck measured, isolation requirement emerges. |

---

## Connection to Other Artifacts

| Artifact | Connection |
|---|---|
| **ADR-004** | Single-Agent Default constraint — if R-009 triggers, re-open ADR |
| **Option Ledger (docs2)** | Single-pattern alternatives documented — R-006 and R-007 are risks of rejecting those alternatives |
| **B1 Risk List** | B1 risks (R-001 through R-005) remain valid; these are new agent-engineering risks |