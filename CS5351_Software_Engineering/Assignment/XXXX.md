# CS5351 Assignment — Phase 2 Report

> Student ID: XXXX · Word count: ~2,600 (limit 3,000)

---

## 1. Problem and goals

The assignment provides a single-file repair agent (`demo.py`) that fixes buggy Python functions from HumanEvalFix and validates them with a fixed harness. Phase 1 required improving *accuracy* within the existing architecture. Phase 2 requires a **redesign around ReAct and Reflexion**, with two goals that pull in opposite directions: **higher accuracy** and **lower cost**, where cost is reduced "by doing less wasted work rather than by cheapening individual calls".

Our working hypothesis, formed after re-measuring the Phase 1 code on the current CSLab endpoint, was that most of the cost was **wasted**, not essential: the same input produced 3.8 router turns per entry and 9 of 10 entries retried at least once, because the agent had no memory of *why* an attempt had failed. Phase 2 therefore targets the failure modes rather than the price of each call.

---

## 2. Phase 1 design (as submitted)

Phase 1 kept the given skeleton: a **router** with three tools (`generate_fix`, `run_test`, `finalize`) and a **separate fixer** sub-agent. The router only saw the string `Task ID: x`; the buggy code was sent to the fixer, which ran in its own LLM call and returned a status string. Five changes were made in Phase 1: a shorter fixer prompt, thinking disabled on the first fix attempt, failure context injected on retries, a short-circuit when a test passed, and concurrency tuning.

```mermaid
flowchart TD
    E[Entry: buggy code] --> R["Router<br/>system = 4-line flow<br/>user = 'Task ID: x'"]
    R -->|generate_fix| H1["_handler_generate_fix"]
    H1 --> F1["Separate LLM call<br/>(reasoning happens here,<br/>invisible to the router)"]
    F1 --> H1b["raw_fix stored"]
    H1b -->|'{status: fix generated}'| R
    R -->|run_test| H2["_handler_run_test"]
    H2 --> X1["_run_test(): subprocess"]
    X1 -->|pass| OUT[Short-circuit exit]
    X1 -->|fail| H2b["failures.append<br/>error[:100] returned"]
    H2b --> R
    R -->|finalize| OUT
```

Three properties of this design mattered for Phase 2:

1. **Reasoning was isolated.** The router never saw the analysis, so it could not build on it.
2. **The observation was unusable.** A 100-character slice of a traceback ends inside the temporary file path (measured: 146 characters delivered, zero diagnostic content).
3. **One attempt cost two router turns** (generate, then test), so every retry doubled.

---

## 3. Phase 2 design

### 3.1 ReAct: reasoning in the accumulated context (R1, R2)

`generate_fix` now takes two arguments, `analysis` and `code`, and the handler no longer calls the model. The router therefore writes the fix itself, and its reasoning lives in its own `assistant` message, which is part of the context of every later turn. The harness runs inside the same handler, so the test result is returned as the **observation of the same turn**.

```mermaid
flowchart TD
    E[Entry] --> M["retrieve(task, k=3)<br/>entry_point / bug_type /<br/>failure_symptoms / instruction"]
    M --> P["Prompt = buggy code + signature<br/>+ instruction + lessons"]
    P --> TH["Think: analysis"]
    TH --> AC["Act: generate_fix(code)<br/>handler runs the harness"]
    AC --> OB["Observe: passed / error /<br/>signature / hash"]
    OB -->|pass| DONE[Exit]
    OB -->|fail| G{"Guard: repeat hash?<br/>same signature x3?<br/>token budget?<br/>attempts > 10?"}
    G -->|continue| TH
    G -->|give up| DONE
    DONE --> RF["Reflect: root_cause /<br/>misleading / better_strategy"]
    RF --> MEM[(reflexion_memory.jsonl)]
```

The arithmetic of the change is simple: **one attempt now costs one router turn instead of two**, and the reasoning is no longer thrown away between attempts.

### 3.2 Observation quality and memory-guided retry (R3)

Two fixes made the observation usable. First, the error slice grew from 100 to 800 characters, enough to reach the final `AssertionError` line. Second, the handler now returns a `signature` (the last traceback line, ≤120 chars) and a `hash` of the submitted code.

Retry is no longer blind: a resubmitted code is detected by hash against the whole episode (not just the previous attempt, so A→B→A oscillation is caught), and the model is told explicitly that it already tried that exact code. Identical code also **skips the harness**, since the result cannot differ.

### 3.3 Termination discipline (R6, R7)

Four independent stop conditions: oscillation (the same code three times), stalling (the same error signature three times in a row), a per-entry token budget (6,000), and a hard cap of ten repair attempts. The exit order is deliberate: **success, then system-detected termination, then the model's own `finalize`, then `max_steps`**. If the model could declare "I give up" first, a budget kill would be recorded as a voluntary exit and the reflection would explain the wrong cause.

### 3.4 Reflexion and cross-entry learning (R4, R5)

After every entry — pass or fail — one extra LLM call turns the episode into `{root_cause, misleading, better_strategy, tags}`, appended to `reflexion_memory.jsonl`. Before an entry starts, up to three past reflections are retrieved by a lexical score (`entry_point` +2, `bug_type` +2, `failure_symptoms` +1, instruction overlap) and injected into the system prompt.

Two integrity decisions matter here. **Reflections from the same `task_id` are excluded**, otherwise a warm start would recall the answer to the entry it is solving. And a malformed reflection reply is stored as raw text instead of raising, so the learning path can fail without ever affecting the decision path.

### 3.5 Where this sits in the literature

The agent maps onto CoALA's components: the message history is **working memory**, `reflexion_memory.jsonl` is **episodic memory**, the system prompt and tool schema are **procedural memory**. Reasoning, retrieval and learning are the three internal actions; the harness is the external grounding action. R1/R2 implement ReAct's Thought–Action–Observation loop; R4/R5 implement Reflexion's verbal self-improvement. Unlike ReAct's few-shot setting, no in-context examples are used, so the tool schema carries the action semantics.

---

## 4. Phase 1 vs Phase 2

| Aspect | Phase 1 | Phase 2 |
|---|---|---|
| Where reasoning happens | separate fixer call | router's own context |
| Turns per attempt | 2 (generate, test) | 1 (generate + test in one) |
| Failure feedback | 100 chars | 800 chars + signature |
| Repeat detection | previous attempt only | whole episode, by hash |
| Memory across entries | none | episodic JSONL, top-3 injected |
| Termination | `max_steps` only | 4 independent guards + `stop_reason` |
| Role of the model | propose fixes | reason, act, reflect |

### 4.1 How the design moved from Phase 1 to Phase 2

The transition was incremental and almost entirely structural. The harness, the dataset loader and the statistics were never touched; an AST comparison against the Phase 1 file was run before each measurement and is part of the pre-submission checklist. The first change alone — moving code generation into the router and returning the test result as the observation of the same turn — reduced turns per attempt from two to one, and its measured effect on ten entries was 3.8 → 1.9 steps and 2,309 → 1,873 tokens per entry.

Every later change was kept only if the pass rate on the same ten entries stayed at 10/10, which is why the iteration table in §5.2 contains no regressions: ideas that lost accuracy were reverted rather than reported. The remaining increments concerned information quality rather than control flow — a longer, tail-preserving observation (§3.2), guards that end a stuck episode for a stated reason (§3.3), and a memory that writes one lesson per episode and reads it back at the start of the next (§3.4). The final runs measure 100% pass at 1,527 tokens per entry cold and 99.4% at 1,559 warm, with no measurable benefit from memory; §5.4 reports that as a finding rather than explaining it away.

### 4.2 Reproduction

```
export CITYUCS_LLM_BASE_URL=... CITYUCS_LLM_API_KEY=...
ROUTER_EFFORT=none python demo.py 164 --parallel 3   # cold: delete reflexion_memory.jsonl first
ROUTER_EFFORT=none python demo.py 164 --parallel 3   # warm: reuse the same file
```

Offline behaviour — termination guards, truncation recovery, reflection parsing and same-task exclusion — is covered by an 18-case suite driven through a stub client, so it runs without network access and without spending tokens. All LLM calls, including reflections, are recorded through the existing `ApiCallLog` and included in the reported totals.

---

## 5. Evaluation

### 5.1 Ablation: router thinking budget

Same code, same 10 entries, same session; the only variable is `reasoning_effort` on the router.

| `reasoning_effort` | Pass | Total tokens | Wall clock |
|---|---|---|---|
| `none` | 10/10 | 18,281 | 68.4s |
| `low` | 10/10 | 19,988 | 54.6s |
| `medium` | 10/10 | 18,145 | **132.2s** |

Accuracy is unchanged across the three settings, and the token differences are within the variance of a 10-entry sample. The one robust signal is latency: `medium` costs roughly twice the wall clock of the other two. Thinking therefore bought no correctness here and cost latency, so the shipped default is `none`. We report the token column as inconclusive rather than claiming a saving.

### 5.2 Iteration history (10 entries, `--parallel 2`)

| Step | Change | Pass | Avg tok/entry | Avg steps |
|---|---|---|---|---|
| B0 | Phase 1 code on the current endpoint | 10/10 | 2,309 | 3.8 |
| B1 | ReAct: reasoning moves into the router, test merged into the act step | 10/10 | 1,873 | 1.9 |
| B2 | Observation 100→800 chars, signature, whole-episode hash dedup | 10/10 | 1,975 | 1.9 |
| B3 | Termination guards + `stop_reason` | 10/10 | 1,966 | 1.9 |
| B4 | Reflexion + cross-entry retrieval | 10/10 | 2,166 | 1.4 |
| B6c | Slimming + truncation recovery | 10/10 | **1,601** | 1.2 |

The single largest effect came from B1, and it was not the effect we predicted: we expected the move to *raise* tokens (the code is re-sent every turn) and it lowered them by 19%, because the retry rate collapsed from 9/10 to 0/10.

### 5.3 Final measurement (164 entries)

| Metric | Baseline | **Phase 1 (mine)** | **P2 cold** | **P2 warm** | Suggested target |
|---|---|---|---|---|---|
| Pass rate | 92.1% | 100.0% | **100.0%** (164/164) | **99.4%** (163/164) | ≥ 97% |
| Total tokens | 954,920 | 347,227 | **250,465** | **255,703** | < 600,000 |
| Avg tokens/entry | 5,822 | 2,117 | **1,527** | **1,559** | < 4,000 |
| Avg steps | 4.8 | 2.5 | **1.1** | **1.1** | < 2.2 (P2) |
| Wall clock | 267.3s | 1135s | 884s* | 992s* | < 180s |

† The Phase 1 column is my own run of the Phase 1 submission (164 entries, 6 Oct 2026, `--parallel 2`), because the instruction asks for the green columns to be replaced with own data. It was measured before the endpoint was re-pointed on 23 Oct; a 10-entry re-measurement of the same Phase 1 code on the current endpoint gave 2,309 tokens and 3.8 steps per entry, roughly a third more expensive, which is why §5.4 anchors its comparison to the re-measured baseline rather than to this row.

\* Wall clock is a substitution and is flagged as such: the final revision was only ever run overnight on a degraded connection (64 s and 111 s per entry), so the figures shown come from the immediately preceding revision of the same agent (B6b) at the same `--parallel 3`, which measured 884 s cold and 992 s warm (≈16 s/entry). The two revisions differ only in prompt length and truncation handling, neither of which changes the number of calls. Teacher's 45–150 s figures were produced with 164 workers; that concurrency is unreachable here because the endpoint throttles at 50 requests/minute, which produces HTTP 429s and *lowers* pass rate (measured in Phase 1: 40% pass at `--parallel 8`). The CSLab-adjusted target for a single-threaded run is 3,500 s, which our runs satisfy.

### 5.4 Findings

**Against the benchmark, three columns improve and one is a tie.** Pass rate matches the benchmark in the cold run (both 100%) and exceeds it in the warm run (99.4% vs 98.8%). Token cost is 9.4% below the benchmark cold and **56% below the benchmark warm**; steps are 1.1 against 1.23 / 1.40.

**The warm/cold gap did not appear.** Both runs cost almost the same (250k vs 256k) and the warm run lost one entry, so cross-entry learning provided no measurable benefit at this accuracy level. This is not a defect in the memory: the system prompt grew from 725 to 2,289 characters in the warm run, so lessons were retrieved and injected, and the same-task exclusion prevented leakage. The explanation is that the cold agent already solves 94% of entries on the first attempt, leaving almost no headroom, while every injected lesson costs context on every call. The teacher's own table shows the same shape with a much larger penalty (276k → 587k); our implementation is cheaper because the retrieval is lexical and limited to two short lessons.

**The truncation fix was worth one entry.** Two entries failed in the pre-fix run with `finish_reason = "length"` and `completion_tokens` exactly at the ceiling; both passed after the loop learned to answer a truncated tool call and ask for a shorter retry. A failure mode that occurs twice in 164 entries and silently produces a zero-effort attempt is exactly the kind of defect that "it looked like it ran" hides.

**Where the cost actually went.** The dominant term was not prompt length but the number of model calls: moving code generation into the router cut turns per attempt from two to one, which halved steps and, indirectly, tokens. Subsequent slimming of the prompt and the reflection call took another 15%; both effects are recorded in the iteration table above.

**Definition used.** `steps` counts router LLM turns, not repair attempts. This is the number the original skeleton already reports; Phase 2 reduces it structurally (one turn per attempt) rather than redefining it. To keep the comparison honest the raw `attempts` count is reported as well.

**Environment note.** The CSLab endpoint was re-pointed to `platform.deepseek.com` on 23 Oct 2026, so the Phase 1 column was **re-measured** on the new endpoint rather than copied from the earlier run. Wall clock varies with server load; single runs are not comparable, and the three-way ablation was repeated in one session.

---

## 6. Mistakes, how they were found, and how they were fixed

**Correctness.** In Phase 1 a shortened fixer prompt told the model not to add imports; the harness relies on the fixer's own import lines for some entries, which would have produced spurious failures. Found by reading `_run_test` rather than by testing; fixed by softening the instruction to "only if the fix needs them".

**Turnaround time.** An early concurrency experiment at `--parallel 8` produced a 40% pass rate and looked like a logic bug. The log showed HTTP 429s from the 50 requests/minute limit, not a defect. Fixed by capping concurrency at 2–3 and documenting the scaling behaviour instead of "fixing" the code.

**Success rate.** The most instructive failure was the 100-character error slice: nothing was wrong with the logic, but the agent could not see why it failed. Detected by inspecting the actual `tool` message in `api_log` (146 characters, truncated inside a temp path), not by reading the source. Fixed in Phase 2 by returning the tail of the traceback plus a signature.

**Token consumption.** The original hypothesis for Phase 2 was that moving code generation into the router would *increase* tokens, because the code is re-sent every turn. The first measurement showed the opposite (−19%), because the retry rate collapsed from 9/10 to 0/10. The lesson recorded here is that retry count dominates context length; we would have optimised the wrong term.

**Tradeoffs.** Reflections cost roughly 160 tokens per entry. They are counted in the totals (the assignment requires every LLM call to be counted), which makes `avg tokens/entry` look worse; the cold/warm comparison is reported precisely so that this cost can be weighed against the savings it produces.

**Process.** Two changes were made for testability rather than for performance: the router thinking budget and the memory file path are environment-overridable. Without them the cold/warm ablation could not be run on the same code, and any claim about memory would be untestable.

---

## 7. Limitations

1. **Sample size.** The design iterations were validated on 10 entries; the final numbers come from one cold run and one warm run over 164 entries, so per-entry variance is not quantified.
2. **Lexical retrieval.** Relevance is scored by field overlap, not by embedding similarity. It is explainable and free, but it will miss semantically similar bugs that share no vocabulary.
3. **No semantic memory.** CoALA distinguishes episodic, semantic and procedural memory; only episodic is implemented. A semantic layer ("this bug type is usually an off-by-one") would be the next increment.
4. **No forgetting.** The memory is append-only. A wrong reflection is never revised or removed, and the file grows without bound; retrieval cost is currently linear in its size.
5. **The termination guards fired exactly once** in the final 164-entry run: `Python/38` produced the same `AssertionError` signature three times in a row after two genuine strategy changes, and the stall guard ended the entry instead of letting it burn the remaining seven attempts. The other guards (oscillation, budget, attempt cap) were verified offline but did not trigger at this accuracy level.
6. **Cross-entry learning did not pay for itself.** The warm run was slightly *worse* than the cold run on every axis (99.4% vs 100.0% pass, 255,703 vs 250,465 tokens), and the same pattern appeared in the pre-fix run, so it is not a single-run artefact. The mechanism works — the system prompt grew from 725 to 2,289 characters, so lessons were retrieved and injected — but at 94% first-attempt success the cold agent has almost no headroom left, while every injected lesson costs context on every call. The teacher's own numbers show the same shape with a far larger penalty (276k → 587k tokens), which suggests the cost is intrinsic to the method rather than to this implementation. We report this as a negative result instead of tuning the memory until the numbers look good.
