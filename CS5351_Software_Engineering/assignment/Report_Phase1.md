# CS5351 Phase 1 Report — Improving the HumanEvalFix Repair Agent

**Student:** YU XXXX ｜ **Student ID:** XXXX ｜ **Date:** 2026-10-06
**Final artifact:** `demo_phase1_final.py` (MD5 `89886cd6f2770a4f703952116418a3a4`)
**Evaluation model:** CS5351/DeepSeek-V4-Flash (CSLab, `llm.cs.cityu.edu.hk`)

---

## 1. Task and Objectives

The task is to improve a given code-repair agent (`demo.py`) on the HumanEvalFix benchmark (164 buggy Python functions with hidden tests). The agent uses an LLM in a tool-calling loop: a **router** decides the next tool call (`generate_fix` → `run_test` → finalize), a separate **fixer** LLM call writes the repaired function, and a **local subprocess** runs the hidden tests and returns pass/fail.

The suggested targets for the CSLab-deployed model are: pass rate > 90%, total tokens < 600,000, average tokens/entry < 4,000, average steps/entry < 4, and single-thread wall clock < 3,500 s. I improved the agent through five controlled experiments, keeping one variable per experiment and measuring on a fixed 10-entry sample (Python/0–9) before validating on the full 164 entries.

## 2. Agent Design (Phase 1)

All changes stay within the allowed scope (harness, statistics, dataset access untouched):

| #  | Change                                                                                                                | Rationale                                                                                                                                                           |
| -- | --------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| C1 | Tightened`FIXER_SYSTEM_PROMPT`: smallest possible change, no refactor/optimize/comments, imports only if required   | Token analysis showed fixer*thinking* dominated per-entry cost; the old prompt left many issues (imports, refactoring, markdown) open for the model to deliberate |
| C3 | First fix attempt runs with`reasoning_effort="none"`; retries keep the escalation (medium → high)                  | Removes the largest single cost on first attempts while preserving deep thinking for hard entries                                                                   |
| C2 | On retries, inject the previous failure output into the fixer message (≤300 chars)                                   | Memory-guided retry: the fixer should know*why* the last attempt failed instead of regenerating blindly                                                           |
| C5 | Terminate the loop immediately when a tool result reports`passed: true` (skip the extra router "finalize" decision) | The finalize round is a redundant LLM call (~500 tokens/entry); the pass state is already known deterministically                                                   |
| C4 | Concurrency policy: run with`--parallel 2` (study in §4)                                                           | Measured rate-limit behavior under different worker counts                                                                                                          |

```mermaid
flowchart TD
    A[main: load entries] --> B[worker: FixerAgent per entry]
    B --> C[agent_loop: router LLM call]
    C --> D{tool call?}
    D -- generate_fix --> E[fixer LLM: attempt with effort none/low/medium/high]
    D -- run_test --> F[_run_test: local subprocess\nhidden tests, 10s timeout]
    E --> C
    F -- "passed: true" --> G[C5: terminate immediately]
    F -- "failed" --> H[record failure] --> C
```

## 3. Experimental Method

- **Fixed samples:** Python/0–9 (10 entries) for single-variable experiments; a strided 20-entry sample (Python/4, 12, …, 156) for C2 (the small sample never retried, so C2 could not be observed there).
- **Protocol:** one change at a time, same command (`python demo.py 10 --parallel 2`), same environment; each result recorded with pass / total tokens / avg tokens / steps / wall clock.
- **Instruments:** the built-in benchmark summary (`results/benchmark_*.md`) plus per-call API logs (`results/api_log_*.json`) to verify mechanisms (e.g., `reasoning_tokens == 0`).
- Backups were kept before every change (`demo_v0/v1/v2/v3`, final).

## 4. Results

### 4.1 Single-variable experiments (10-entry sample, parallel 2)

| Experiment                    | Pass  | Total tokens | Avg tok/entry | Steps | Wall   |
| ----------------------------- | ----- | ------------ | ------------- | ----- | ------ |
| v0 baseline                   | 10/10 | 26,608       | 2,660         | 3.0   | 84.2s  |
| C1 prompt tightening          | 10/10 | 24,979       | 2,497         | 3.0   | 94.3s* |
| C3 thinking off (1st attempt) | 10/10 | 16,245       | 1,624         | 3.0   | 36.8s  |
| C5 loop short-circuit         | 10/10 | 11,289       | 1,128         | 2.0   | 24.4s  |

*Wall-clock differences are dominated by platform noise (entry-sum also moved); token/steps metrics are the reliable signals.

### 4.2 C2 memory-guided retry (20-entry strided sample)

| Version | Pass  | Total tokens | Avg tok/entry | Steps | Business retries |
| ------- | ----- | ------------ | ------------- | ----- | ---------------- |
| Pre-C2  | 20/20 | 46,110       | 2,305         | 3.4   | 4                |
| Post-C2 | 20/20 | 52,252       | 2,612         | 3.5   | 5                |

See §5.3 for the honest interpretation.

### 4.3 C4 concurrency scaling (same 10 entries, consecutive runs)

| Workers | Wall   | Pass            | 429 retries |
| ------- | ------ | --------------- | ----------- |
| 1       | 45.0s  | 10/10           | 0           |
| 2       | 90.8s* | 10/10           | 8           |
| 4       | 95.6s  | 8/10 (2 errors) | 29          |
| 8       | 27.2s  | 4/10 (6 errors) | 37          |

*Quota accumulates across back-to-back runs; a clean parallel-2 run measured 36.8s. The account hard limit is **50 requests/min**.

### 4.4 Final validation (164 entries, parallel 2)

| Metric                     | Target    | Final result                                          |
| -------------------------- | --------- | ----------------------------------------------------- |
| Pass rate                  | > 90%     | **100% (164/164)**, 0 errors                    |
| Total tokens               | < 600,000 | **347,227**                                     |
| Avg tokens/entry           | < 4,000   | **2,117**                                       |
| Avg steps/entry            | < 4       | **2.5**                                         |
| Wall clock (single-thread) | < 3,500s  | **2,267.9s** (entry-sum; 1,135.1s at 2 workers) |

## 5. Mistakes, Discoveries and Trade-offs

**5.1 Import-ban near-miss (C1).** The first plan proposed forbidding imports in the fixer output. Before applying it, I verified the dataset: all 164 entries have an *empty* `import` field, so the harness falls back to the imports written by the fixer (19 entries need typing names; 7 entries call `math.`/`re.`/`collections.` in the body). Forbidding imports would have broken those entries. The prompt was changed to "do not add imports unless the fixed code requires them". *Lesson: verify assumptions against the data before trusting a plausible-sounding design.*

**5.2 Prompts cannot control thinking variance (C1).** Tightening the prompt reduced average fixer reasoning by ~17% but with huge variance (one entry 1,192→60; another 1,314→1,586). The decisive lever was the system-level thinking switch (C3), not wording. *Lesson: measure mechanism, not anecdotes.*

**5.3 Memory-guided retry shows no measurable gain in the small sample (C2).** Retries stayed roughly the same (4→5, noise-dominated), and each retry prompt grew ~100–120 tokens. The likely reason: retries already run with thinking enabled (medium/high), whose reasoning tends to cover the error information anyway. I kept the change deliberately: the teacher explicitly requires memory-guided retry, it is cheap (only retrying entries pay), and it is the foundation for the Phase 2 Reflexion loop. *Lesson: keep a requirement-aligned design even when the local sample cannot demonstrate its value; report the trade-off honestly.*

**5.4 High concurrency backfires (C4).** At 4–8 workers, exponential-backoff sleeps fully offset parallelism (4 workers were *slower* than 1), and exhausted retries turned entries into errors. The dataset and account limits (50 req/min) make `--parallel 2` the right operating point. *Lesson: concurrency is constrained by the service, not by local compute.*

**5.5 Loop short-circuit required an audit (C5).** Removing the finalize round changes when the loop stops, so I verified the judge still reads the last `passed` tool result and that no harness/statistics code was touched (verified by diff against the original: 33 changed lines, all in the agent-layer code).

## 6. Journey and Findings

The journey went from 2,660 → 2,497 → 1,624 → 1,128 avg tokens/entry on the sample through four validated steps (C1, C3, C5 plus the concurrency policy). The two structural changes dominated: **turning off first-attempt thinking (−35%)** and **terminating as soon as the test passes (−30%)**. On the full 164 entries the agent reached 100% pass with 347,227 tokens — the full run costs more per entry than the sample (2,117 vs 1,128) because 39 entries needed business retries, whose thinking-enabled retries are expensive (203,334 of 347,227 tokens came from those 39 entries; the worst entry took 10 steps / 15,545 tokens).

Compared with the teacher's CSLab reference run (92.1% pass, 280,814 tokens, 1,712 tok/entry, 3.2 steps, 1,447s at 2 workers), the final agent wins on pass rate (100% vs 92.1%), steps (2.5 vs 3.2) and wall clock (1,135s vs 1,447s at the same 2 workers), while spending more tokens on retries (347k vs 281k) — a deliberate accuracy-over-tokens trade-off enabled by the retry ladder.

## 7. Conclusion and Next Steps

All CSLab targets are met with margin (100% / 347k / 2.117k / 2.5 / 2,267.9s). The main cost driver in the final configuration is retry entries with deep thinking — a lever for Phase 2, where ReAct + Reflexion will use stored reflections to avoid repeated blind retries and cut wasted work further.

*Reproducibility: all runs used `python demo.py <N> --parallel 2` on CSLab `CS5351/DeepSeek-V4-Flash`; logs in `logs/`, per-call data in `results/`, experiment log in `logs/实验记录.md`.*
