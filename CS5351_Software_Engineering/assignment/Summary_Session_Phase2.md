# Phase 2 — Summary of the OpenCode Session

> One-session summary of the work directed through OpenCode. Word count: ~880.

## What the session set out to do

Phase 2 asked for a repair agent redesigned around ReAct and Reflexion, "both more accurate and cheaper to run", with the cost reduction coming from doing less wasted work rather than from cheaper calls. My first action was not to write code but to measure what the Phase 1 agent was actually doing on the current endpoint. Ten entries showed 3.8 router turns per entry and retries on 9 of 10 — that is, the baseline was already spending most of its budget re-discovering failures it had already seen. That measurement set the agenda for everything that followed.

## How the session proceeded

**Measurement before design.** The endpoint had been re-pointed to a different backend two weeks earlier, so I re-measured the Phase 1 code instead of trusting the numbers in my old log. This turned out to matter: steps had doubled (2.0 → 3.8) and per-entry cost had risen 40%.

**One structural change, verified alone.** The isolated fixer call was removed and the router was given the code as an argument of `generate_fix`, with the harness running inside the same handler. Effect on ten entries: steps 3.8 → 1.9, tokens −19%. This contradicted my prediction (I expected token cost to rise, because the code is now re-sent every turn); the retry rate collapsing from 9/10 to 0/10 dominated.

**Information quality next.** The observation was a 100-character slice of a traceback that ended inside a temporary path — I found this by reading the actual `tool` message in the API log, not by reading the source. It was replaced with an 800-character tail plus a traceback signature and a code hash, which also let identical resubmissions skip the harness entirely.

**Guards before memory.** Termination was implemented first — oscillation, stalling, token budget, attempt cap — because a reflection cannot describe why an episode ended if the loop has no notion of ending. Exit precedence matters: success, then system-detected termination, then the model's own `finalize`, so a budget kill cannot be recorded as a voluntary exit.

**Memory last, and measured as an experiment.** Reflection writes one JSON episode per entry; retrieval scores past lessons by `entry_point`, `bug_type`, `failure_symptoms` and instruction overlap, and excludes records from the same task so a warm start cannot recall its own answer.

## Where the assistant was wrong, and how it was caught

1. **A patch that deleted live code.** An edit whose end-marker spanned `RETRY_MAX` removed that constant and two others. `py_compile` passed; the failure appeared only as `NameError` when the module was imported. Fixed by narrowing the marker and re-applying from a backup. Lesson: syntax checking is not execution.
2. **A confident claim that turned out false.** I reported that the termination guards "never fired". Reviewing a later run, `Python/38` had in fact been stopped by the stall guard after three identical signatures. The report was corrected.
3. **A prediction in the wrong direction.** I expected the ReAct change to increase tokens. It reduced them by 19%. The explanation — retries, not context length, dominate cost — is now the main finding.
4. **An untested assumption about `max_tokens`.** Two entries failed with `completion_tokens` exactly at the ceiling and `finish_reason = "length"`, which made the loop exit silently with no repair attempted. Fixed by answering the truncated tool call and asking for a shorter retry.

## Verification discipline

Three layers, cheapest first: an 18-case offline suite through a stub client (no tokens), a 10-entry smoke test on the live model, then the 164-entry runs. Two full runs were executed before the final patch and two after, because a change that only moves a number in a small sample is not evidence.

## Outcome

| Metric | Benchmark cold | This agent cold | Benchmark warm | This agent warm |
|---|---|---|---|---|
| Pass rate | 100% | 100.0% | 98.8% | 99.4% |
| Total tokens | 276,337 | 250,465 | 587,141 | 255,703 |
| Tokens / entry | 1,685 | 1,527 | 3,580 | 1,559 |
| Steps / entry | 1.23 | 1.1 | 1.40 | 1.1 |

## What I would do differently

I would measure before predicting, and I would not merge several changes into one run: the final slimming was applied as a set, so its individual contributions are estimated from the patch rather than measured. I would also have written the offline test suite before the second refactor, not after the first full run — the truncation defect was already visible in the logs and cost two wasted entries to diagnose.

The most useful thing this assignment taught me is that an agent's cost is dominated by how often it repeats work, not by how verbose each call is. Optimising prompts is the cheap lever; removing the need for a retry is the expensive one.
