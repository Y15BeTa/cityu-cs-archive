# Architecture Blueprint: B3 (B2 + Harness Engineering)

> **Purpose**: Harness-layer structure extending B1 Architecture Blueprint and B2 Architecture Blueprint. Defines how production mechanisms (Crash Recovery, Resilience, Deployment Safety, Context Assembly) wrap B1/B2 elements.
> **Created**: 2026-07-19
> **Source**: ADR-005, SA.13 slides

---

## 1. Scope

This blueprint adds the harness layer — the production mechanisms that make B2's agent survive crashes, handle failures, and manage context.

| In Scope (ADD Round 3) | Not In Scope |
|---|---|
| WAL, Idempotency, Atomic Write, Lease | B2 patterns (ReAct, Reflection, Reflexion) — unchanged |
| Retry, Circuit Breaker, Degrade | B1 pipeline stages — unchanged |
| Canary, Gate, Rollback, Replay | Multi-agent orchestration (B2 Part B) |
| Six-layer prompt, compaction, re-injection | Code generation (Code-Gen Governance) |

---

## 2. Harness Layer Architecture

```
┌────────────── B2 Agent ──────────────┐
│  ReAct → Reflection → Reflexion      │
└──────────────────────────────────────┘
                  │
    ┌─────────────┼─────────────┐
    │             │             │
    ▼             ▼             ▼
┌────────┐ ┌──────────┐ ┌──────────────┐
│ CRASH  │ │RESILIENCE│ │   CONTEXT    │
│RECOVERY│ │ PATTERN  │ │  ASSEMBLY    │
└────────┘ └──────────┘ └──────────────┘
    │             │             │
    ▼             ▼             ▼
┌──────────────────────────────────────┐
│         B1 Pipeline                   │
│  Sanitize → AI Interpret → Policy    │
└──────────────────────────────────────┘
```

---

## 3. Component Responsibilities

| Component | Responsibility | Pattern | Wraps |
|---|---|---|---|
| EventLog | Append ToolInvoked/ToolResult before/after every tool call | Crash Recovery | ToolDispatcher (B2 ReAct) |
| IdempotencyCache | Cache result by claim_id; skip duplicate on retry | Crash Recovery | Policy Core (B1 #5) |
| CircuitBreaker | CLOSED→OPEN→HALF_OPEN; degrade AI, never Policy Core | Resilience | LLMVhisAdjudicator (B1 #2) |
| ContextAssembler | Six-layer prompt; compact at 85%; re-inject invariants | Context Assembly | ThoughtHandler (B2 ReAct) |

---

## 4. Composition Interface Contract

| From | To | Contract |
|---|---|---|
| EventLog.append() | ToolDispatcher.call() | WAL write MUST complete before tool executes. WAL write failure → REVIEW. |
| IdempotencyCache.lookup() | Policy Core | Same key → cached result. No key → compute, cache, return. |
| CircuitBreaker.call() | LLMVhisAdjudicator._call_model() | CLOSED: call through. OPEN: return cached/fallback. HALF_OPEN: test call. |
| ContextAssembler.compact() | ThoughtHandler | `compact()` returns `{summary, retained_invariants}`. Invariants at ≤200 tokens after compaction. |

---

## 5. Connection to B1/B2 Blueprints

| B1/B2 Section | B3 Extension |
|---|---|
| B1 §4 — Sanitize, AI Interpret, Policy Core | EventLog wraps every tool call reaching these elements |
| B2 §3 — ThoughtHandler, Critic, EpisodicMemoryStore | Circuit breaker on AI calls — Critic continues independently. WAL protects EpisodicMemoryStore writes. |
| B2 §6.5 — Composition Interface Contracts | New contracts added for harness-layer cross-cutting |
| B1 §9 — Observability | WAL events linked to ObservabilityStore for audit completeness |