# B3.1 Delta Specification — Coding Agent Handoff

> **Purpose**: This is the coding agent's handoff document. It tells the agent exactly which B3 elements are OBSOLETED, ADDED, MODIFIED, and FROZEN. Read BEFORE writing any code.
> **Source**: ADD-R Steps 5a–5b, B3.1 transformations T1–T5. Derived from ADR-005 revision.

## OBSOLETED — MUST NOT use (zero imports must remain)

| Element | Location | Replaced By | Reason |
|---|---|---|---|
| `ContextAssembler` (shared instance) | `vhis/B3/src/context_assembler.py` | `DecisionContextAssembler` + `ExplanationContextAssembler` | T1: Split — 1 element served 2 paths with different content policies. Decision path needs full ReAct trace; explanation path needs policy context only. |
| Shared `CircuitBreaker` on `LLMVhisAdjudicator` | `vhis/B3/src/circuit_breaker.py` | Separate CB per adjudicator instance | INV-009: failure isolation per path. Shared CB couples decision and explanation failure modes — a decision failure opens CB for explanations too. |
| Shared `RetryHandler` on `LLMVhisAdjudicator` | `vhis/B3/src/retry_handler.py` | Separate retry per adjudicator instance | INV-009: retry on explanation path must not block decision path. |

## ADDED — MUST create in vhis/B3.1/src/

| Element | Module | Responsibility | Transformation | Allowed Caller | Input/Output Contract |
|---|---|---|---|---|---|
| `DecisionContextAssembler` | `decision_context.py` | Assemble 6-layer prompt for decision path. Content: system, instructions, retrieved (plan type, limits, precedent), history (full ReAct trace), state (resolved facts), user message. | T1 | `ThoughtHandler` | `assemble_with_budget(layers) → messages: list[dict]` |
| `ExplanationContextAssembler` | `explanation_context.py` | Assemble 6-layer prompt for explanation path. Content: system (explanation role), instructions (required sections), retrieved (policy context text ONLY), history (MUST be empty), state (resolved facts from decision), user message. | T1 | `ExplanationAdjudicator` | `assemble_with_budget(layers) → messages: list[dict]` |
| `ExplanationVerifier` | `explanation_verifier.py` | Three deterministic gates. Section gate: Diagnosis, Policy Limit, Decision labels with non-empty content. Vocabulary gate: all substantive terms ⊆ policy vocabulary ∪ resolved facts. Instantiation gate: claim-specific values in each section. On any failure → template fallback from resolved facts. | T2 | `ExplanationAdjudicator` | `verify(llm_output, policy_context, resolved_facts) → {passed: bool, failed_gate: str, fallback: str}` |
| `ExplanationCritic` | `explanation_critic.py` | LLM-based critic for reasoning quality. Returns structured verdict: `{passed: bool, reason: VAGUE|UNRELATED|HALLUCINATION, feedback: str}`. Runs AFTER Verifier passes — only judges reasoning, not vocabulary. | T3 | `ExplanationLoopController` | `evaluate(explanation, resolved_facts) → {passed: bool, reason: enum, feedback: str}` |
| `ExplanationLoopController` | `explanation_loop.py` | Bounded loop: Verifier → Critic → {pass→output, fail→regenerate}. Max 3 iterations total. On exhaustion → escalate to HITL with template fallback. | T3 | `ExplanationAdjudicator` | `run(explanation, context, facts, max_iter=3) → {verdict: ACCEPT|HITL, explanation: str}` |
| `DecisionAdjudicator` | `decision_adjudicator.py` | Decision path adjudicator with own CB/Retry. Split from `LLMVhisAdjudicator`. Own circuit breaker and retry handler instances — independent from explanation path. | T1 | `ThoughtHandler` | `evaluate(prompts, notes) → dict` |

## MODIFIED — changes reflected in B3.1/src/ (B3 code unchanged)

| Change | Location | Reason |
|---|---|---|
| `LLMVhisAdjudicator` split into `DecisionAdjudicator` + `ExplanationAdjudicator` | `vhis/B3.1/src/decision_adjudicator.py` (+ explanation adjudicator logic in B3.1/src/) | T1: Each path gets independent CB/Retry. DecisionAdjudicator wraps same AI call but with own resilience. ExplanationAdjudicator handles `generate_explanation()` path. |
| `ContextAssembler` renamed to `DecisionContextAssembler` | `vhis/B3.1/src/decision_context.py` | T1: Clarity — explanation path gets own `ExplanationContextAssembler` with different content policy. |
| NFR-002 split into sub-REQs | `vhis/docs/req/req-registry.yaml` (reference) | T5: NFR-002-A (context assembly per path → `ExplanationContextAssembler`), NFR-002-B (required sections → `ExplanationVerifier` section gate), NFR-002-VOCAB (vocabulary gate → `ExplanationVerifier` vocabulary gate). Original NFR-002 retained as validation. |
| HITL extended for bounded-loop escalation | `vhis/B3.1/src/explanation_loop.py` integrates with B3 HITL | T3: On loop exhaustion, escalate to HITL with template fallback as placeholder. |

## FROZEN — MUST NOT modify (read only, all tests pass, no transformation targets)

### B1 (IMMUTABLE)
- `vhis/B1/src/vhis_lab_student.py` — SafeAiAdjudicator, LLMVhisAdjudicator (original), ObservabilityStore, ddmin, IAiAdjudicator
- `vhis/B1/src/policy_core.py` — `plan_limit()`, `enforce_business_limits()`
- `vhis/B1/src/review_checkpoint.py` — ReviewCheckpointStore

### B3 (FROZEN)
- `vhis/B3/src/thought_handler.py` — ReAct loop (unchanged, uses DecisionAdjudicator via new import)
- `vhis/B3/src/tool_dispatcher.py` — Tool router + WAL wrapping (unchanged)
- `vhis/B3/src/critic.py` — Reflection critic (unchanged on decision path, new ExplanationCritic added on explanation path)
- `vhis/B3/src/episodic_memory_store.py` — Reflexion memory (unchanged)
- `vhis/B3/src/event_log.py` — WAL (unchanged)
- `vhis/B3/src/idempotency_cache.py` — Idempotency (unchanged)
- `vhis/B3/src/atomic_checkpoint.py` — Atomic write (unchanged)
- `vhis/B3/src/lease_manager.py` — Lease (unchanged)
- `vhis/B3/src/deployment_gate.py` — Canary deploy (unchanged)

### B3 OBSOLETED (from above) — also frozen in place, never imported
- `vhis/B3/src/context_assembler.py` — OBSOLETED. Replaced by split assemblers.
- `vhis/B3/src/circuit_breaker.py` — OBSOLETED as shared instance. B3.1 creates new instances per adjudicator.
- `vhis/B3/src/retry_handler.py` — OBSOLETED as shared instance. B3.1 creates new instances per adjudicator.

## Cross-Reference: Transformation → Specification

| T | Transformation | OBSOLETED | ADDED | MODIFIED |
|---|---|---|---|---|
| T1 | Split Element | ContextAssembler, shared CB, shared Retry | DecisionContextAssembler, ExplanationContextAssembler, DecisionAdjudicator | LLMVhisAdjudicator split |
| T2 | Add Deterministic Gate | — | ExplanationVerifier | — |
| T3 | Add Bounded Loop | — | ExplanationCritic, ExplanationLoopController | HITL extended |
| T4 | Instantiate Pattern | — | — | — (same pattern as T2, different path) |
| T5 | Split REQ | — | — | NFR-002 split into A/B/VOCAB |