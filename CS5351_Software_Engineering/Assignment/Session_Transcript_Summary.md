# Summary of Session Transcript — CS5351 Phase 1

**Scope.** This summary covers the work session in which I directed the AI coding agent (OpenCode) to understand, instrument, modify, and evaluate the given HumanEvalFix repair agent (`demo.py`). All benchmark runs used the school endpoint `llm.cs.cityu.edu.hk` with the model `CS5351/DeepSeek-V4-Flash`, as required for assessment. The final artifact is `demo_phase1_final.py`, MD5 `89886cd6f2770a4f703952116418a3a4`; the raw conversation was exported with `/export` as `logs/opencode会话_phase1_20261006_ses-f01b.md`.

**Environment and governance.** OpenCode ran inside WSL (Ubuntu) on the project directory, connected to the school's CSLab gateway; I verified the resolved endpoint host and model name before any run. I placed a project-level `AGENTS.md` in the directory stating the assignment's hard rules (keep the harness and statistics intact, no hardcoded answers, no extra frameworks, no MCP, count all LLM tokens), so the agent followed them at every step. Version backups were kept before each change (`demo_v0`…`v3`, final).

**Session narrative.**

1. **Baseline.** Ran the untouched skeleton on 10 entries (`python demo.py 10 --parallel 2`): 10/10 pass, 26,608 tokens, 2,660 tok/entry, 3.0 steps, 84.2s.
2. **Code study.** Asked the agent to explain the router/fixer tool-calling loop; produced an architecture diagram and an inventory of the eight "STUDENT WORK" modification points.
3. **Token forensics.** Analyzed per-call logs (`results/api_log_*.json`): fixer *thinking* tokens dominated per-entry cost and varied widely (578–2,049, mean ~1,076), while router cost was nearly constant across its three calls.
4. **C1 — fixer prompt.** Tightened `FIXER_SYSTEM_PROMPT` (smallest possible change; no refactor/optimize/comments). Before applying, I verified the dataset: all 164 entries have an empty `import` field, so the harness falls back to fixer-written imports (19 entries need typing names; 7 call `math.`/`re.`/`collections.`); an initial "no imports" wording was corrected to "imports only if required". Result: 24,979 tokens (2,497/entry), 10/10 pass.
5. **C3 — thinking switch.** First fix attempt uses `reasoning_effort="none"`; retries keep the medium→high escalation. Verified in the API logs that `reasoning_tokens` on first attempts is exactly 0. Result: 16,245 tokens (1,624/entry), 36.8s, 10/10.
6. **C4 — concurrency study.** Ran workers 1/2/4/8: 429 retries 0/8/29/37; pass 10/10/8/10/4/10. The account hard limit is 50 requests/min; backoff sleeps offset parallelism at high concurrency, so the full run uses `--parallel 2`. (A clean parallel-2 run measured 36.8s; quota accumulates across back-to-back runs.)
7. **C2 — memory-guided retry.** Strided 20-entry sample before/after: 46,110 → 52,252 tokens, retries 4→5, 20/20 pass. No measurable gain in this sample (retries already run with thinking, which tends to cover the error information), and each retry prompt grew ~100–120 tokens; kept deliberately because the requirement calls for it and only retrying entries pay.
8. **C5 — loop short-circuit.** The loop now terminates immediately when a tool result reports `passed: true`, removing the redundant finalize round (~500 tokens/entry). Result: 11,289 tokens (1,128/entry), 2.0 steps, 24.4s, 10/10; I audited that the judge still reads the last `passed` tool result and that harness/statistics code is untouched (diff against the original: 33 changed lines, all in agent-layer code).
9. **Final full run.** Frozen file (MD5 recorded), 164 entries, `--parallel 2`: **164/164 pass, 0 errors, 347,227 tokens, 2.5 steps/entry, wall 1,135.1s at 2 workers (single-thread equivalent 2,267.9s)**. 125 entries passed on the first attempt (~1,151 tokens each); 39 retried entries consumed 203,334 of the total (worst: 10 steps / 15,545 tokens).

**Output and result comparison.**

| Metric | Suggested target | Teacher CSLab reference | Final agent |
|---|---|---|---|
| Pass rate | > 90% | 92.1% | **100% (164/164)** |
| Total tokens | < 600,000 | 280,814 | **347,227** |
| Avg tokens/entry | < 4,000 | 1,712 | **2,117** |
| Avg steps/entry | < 4 | 3.2 | **2.5** |
| Wall clock (2 workers) | — (single-thread < 3,500s) | 1,447s | **1,135.1s** (single-thread equiv. 2,267.9s) |

**Key lessons.** (1) Prompt wording cannot control thinking variance — the system-level switch was decisive, and I verified it via `reasoning_tokens` rather than by assumption. (2) The largest savings came from removing redundant work (the finalize round) rather than from cheapening single calls. (3) Usable concurrency is defined by the service's rate limit, not local compute. (4) A plausible design (banning imports) was caught only by checking the data first — verify before trusting.

**Mistakes and corrections (highlights).** (1) The import-ban near-miss was caught by dataset verification before running. (2) C2 showed no in-sample gain at a small token cost; kept per requirement with an honest trade-off note. (3) High concurrency produced 429-driven entry errors; the operating point moved to parallel 2, and the quota-accumulation effect across consecutive runs was documented.

**Artifacts.** `logs/实验记录.md`; `logs/全量_phase1_*.txt`; `results/benchmark_*.md/json` (final: `benchmark_20261006_061952`); `results/api_log_*.json`; backups `demo_v0…v3` and `demo_phase1_final.py`; session export `logs/opencode会话_phase1_20261006_ses-f01b.md`.
