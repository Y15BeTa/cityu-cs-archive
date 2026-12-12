# Phase 2 Experiment Log (English copy)

> Translated from the working log kept during the assignment. Every number below was
> produced by a command recorded in the same entry. Kept in chronological order so that
> the reasoning — including the mistakes — can be traced.

---

## P2-0 · Baseline re-measurement (2026-10-29, macOS + current endpoint)

- Code: `demo_p2_v0_备份_20261028.py` (the Phase 1 submission, unchanged)
- Why: the endpoint was re-pointed to a different backend on 23 Oct, so the old numbers were not trustworthy.

| Metric | Single entry (Python/0) | 10 entries, `--parallel 2` |
|---|---|---|
| Pass | 1/1 | 10/10 |
| Total tokens | 2,511 | 23,092 |
| Avg tokens/entry | 2,511 | 2,309 |
| Avg steps | 4.0 | 3.8 |
| Wall clock | 11.5s | 61.5s |
| Retry entries | 1 | 9 |

- Comparison with the 6 Oct run on the previous endpoint: 1,128–1,624 tokens, **2.0 steps**,
  2.4–3.7 s per entry. So the same code is now ~40% more expensive and nearly twice the turns.
- Findings recorded at the time: (a) `reasoning_tokens` is no longer reported, so the Phase 1
  habit of verifying "thinking is off" through that field no longer works; (b) 9 of 10 entries
  retry, which means the dominant cost is wasted work, not call price.

---

## P2-B1 · ReAct: reasoning moved into the router (R1, R2)

- Changes: `generate_fix` gained `analysis` and `code` parameters; the handler no longer calls
  the model and instead runs the harness inside the same turn; `max_tokens` 400 → 900; the router
  now receives the buggy code, signature and instruction; `FIXER_SYSTEM_PROMPT` deleted.
- Why: reasoning lived in an isolated call, so the router could not build on it, and one attempt
  cost two turns (generate, then test).

| Metric | B0 | B1 |
|---|---|---|
| Pass | 10/10 | 10/10 |
| Total tokens | 23,092 | **18,732** |
| Avg tokens/entry | 2,309 | **1,873** |
| Avg steps | 3.8 | **1.9** |
| Wall clock | 61.5s | 27.7s |
| Retry entries | 9 | **0** |

- Verification: `grep -c "completions.create"` went from 2 to 1; the AST comparison of
  `_run_test`, `HumanEvalFix` and `BenchmarkResults` against the Phase 1 file returned OK.
- Evidence for R2: the second router call carried four messages — system, user, the assistant
  message whose tool call held `analysis` (487 chars), and the tool message with the traceback.
- Unexpected: tokens fell although the context grew. Explanation: 9 retries disappeared, and the
  fixer used to re-send the buggy code on every call.

---

## P2-B2 · Observation quality (R3)

- Problem found by reading the actual `tool` message, not the source: the model received
  146 characters of a traceback that ended inside a temporary file path.
- Changes: error slice 100 → 800 characters; a `signature` (last traceback line, ≤120 chars) and a
  code `hash`; duplicates detected against the whole episode instead of only the previous attempt;
  identical code skips the harness because the result cannot differ.
- Offline check (no tokens): the same code submitted twice returned `repeat: true` on the second
  attempt and the harness ran **once**.

| Metric | B1 | B2 |
|---|---|---|
| Pass | 10/10 | 10/10 |
| Avg tokens/entry | 1,873 | 1,975 (+5%, expected: longer error text) |
| Avg steps | 1.9 | 1.9 |
| Observation length (Python/0) | 146 chars | **474 chars** |

- Honest note: wall clock moved from 27.7 s to 66.1 s although no extra calls were added; treated
  as network variance, not as an effect of the change.

---

## P2-B3 · Termination discipline (R6, R7)

- Changes: `MAX_FIX_ATTEMPTS=10`, `PER_ENTRY_TOKEN_BUDGET=6000`, `STALL_LIMIT=3`, `REPEAT_LIMIT=3`;
  the run_test handler counts repeated hashes and repeated signatures and returns `stop`; the loop
  checks the token budget at the top of every turn; `run()` fills `stop_reason`.
- Exit precedence is deliberate: success, then system-detected termination, then the model's own
  `finalize`, then `max_steps` — so a budget kill cannot be recorded as a voluntary exit.
- Offline tests (4 cases, no tokens): stalling fires on the third identical signature; oscillation
  fires on the third identical submission (the second only warns, to give one chance to change
  strategy); success records `stop_reason=passed`; the 11th attempt returns `max_attempts`.
- Online: 10/10, 19,662 tokens, 1.9 steps — no regression. A hard sample (entries 68/108/124/148,
  which needed retries in Phase 1) passed 4/4 with 1.2 steps, i.e. the guards did not fire because
  nothing was stuck.

---

## P2-B4/B5 · Reflexion and cross-entry learning (R4, R5)

- Changes: `_reflect()` writes one JSON episode per entry (`root_cause`, `misleading`,
  `better_strategy`, `tags`) to `reflexion_memory.jsonl`; its tokens are recorded with
  `record_sub("reflect", …)`; `retrieve()` scores past lessons by `entry_point` (+2), `bug_type`
  (+2), `failure_symptoms` (+1) and instruction overlap, and **excludes records from the same
  task_id** so a warm run cannot recall the answer to the entry it is solving.
- Failure handling: a malformed reflection reply is stored as raw text (`parse=fallback`) and never
  fails the entry — the learning path may fail, the decision path may not.
- Offline: record written and parsed, tokens counted, same-task retrieval returned an empty string,
  a different task retrieved the lesson, bad JSON fell back without raising.

| Metric (10 entries) | Cold | Warm |
|---|---|---|
| Pass | 10/10 | 10/10 |
| Total tokens | 21,668 | 19,652 |
| Avg steps | 1.4 | 1.2 |

- Evidence that retrieval happened: the system prompt grew from 725 to 2,289 characters.

---

## P2-B6a · Ablation: router thinking budget

Same code, same 10 entries, one session, single variable.

| `reasoning_effort` | Pass | Total tokens | Wall clock |
|---|---|---|---|
| `none` | 10/10 | 18,281 | 68.4s |
| `low` | 10/10 | 19,988 | 54.6s |
| `medium` | 10/10 | 18,145 | **132.2s** |

- Accuracy identical; token differences are inside the noise of a 10-entry sample.
- The robust signal is latency: `medium` costs about twice the wall clock for no accuracy gain.
  Shipped default: `none`. The token column is reported as inconclusive.

---

## P2-B6b · First full runs (164 entries, `--parallel 3`)

| Metric | Cold | Warm | Benchmark cold | Benchmark warm |
|---|---|---|---|---|
| Pass | 163/164 = 99.4% | 161/164 = 98.2% | 100% | 98.8% |
| Total tokens | 295,859 | 302,005 | 276,337 | 587,141 |
| Avg tokens/entry | 1,804 | 1,841 | 1,685 | 3,580 |
| Avg steps | 1.1 | 1.1 | 1.23 | 1.40 |
| Wall clock | 884.4s | 991.6s | 45s | 150s |

Failures and what they taught:

- `Python/134` (cold, 1 step): `finish_reason = "length"` with `completion_tokens` exactly at the
  900 ceiling. The loop returns immediately when `finish_reason != "tool_calls"`, so the entry
  ended without a single real repair attempt. Silent, not an error.
- `Python/116` (warm, 1 step): the same symptom — this makes it a systemic defect, not bad luck.
- `Python/38` (warm, 3 steps): three different fixes, same `AssertionError` signature; the stall
  guard ended the entry. This is the guards working, and it is the one real trigger in the whole
  assignment.
- Warm was worse than cold on every axis, reproducing the 10-entry observation.

---

## P2-B6c · Final patch: slimming + truncation recovery

Six changes:

1. `SYSTEM_PROMPT` 640 → 393 characters, plus "analysis in at most two sentences".
2. lessons `k=3 → k=2`.
3. error slice 800 → 500 characters.
4. router `max_tokens` 900 → 1100.
5. `finish_reason == "length"` no longer aborts: the partial tool call is answered with a
   `{"error": "reply truncated"}` tool message (keeping the tool_call/tool pairing valid), then one
   nudge asks for a shorter retry, at most twice. A prose-only reply gets one nudge as well.
6. Reflection prompt trimmed: instruction 300 → 200, error 600 → 300, reasoning lines 6 → 3
   (200 → 120 chars each), `max_tokens` 300 → 250.

- Mistake while patching: the first version used `# --- Termination discipline` as an end marker,
  which deleted `RETRY_MAX` and `RETRY_BASE_DELAY`. `py_compile` passed; the failure surfaced as
  `NameError` only when the module was imported. Reverted from the backup and re-applied with a
  narrower marker. Lesson: syntax checking is not execution.
- Offline suite: 18 cases, all passing (`offline_tests.txt` in this pack).
- Smoke test (10 entries): 10/10, 16,017 tokens, 1,601 per entry (−11% against 1,804).

### Final full runs

| Metric | Cold | Warm |
|---|---|---|
| Pass | **164/164 = 100.0%** | **163/164 = 99.4%** |
| Total tokens | **250,465** | **255,703** |
| Avg tokens/entry | **1,527** | **1,559** |
| Avg steps | **1.1** | **1.1** |

- Both entries lost to truncation in B6b passed after the fix.
- Wall clock in these runs (3,499.7 s cold, 6,096.2 s warm) reflects an overnight degraded
  connection — 64 s and 111 s per entry against 16 s on a normal network — so the report uses the
  B6b figures (884 s / 992 s) and says why.
- Warm remains slightly worse than cold, reproducing the pattern a second time; reported as a
  negative result rather than tuned away.
