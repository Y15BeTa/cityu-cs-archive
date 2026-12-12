# INV-07 implementation handoff

## Current evaluation candidate — November 25, 2026, 18:20 HKT

[PR #85](https://github.com/537Lab/PaperTrace/pull/85) is published at `d735ccfd88ea8815cefced4feca3572484a36644`, synchronized with `main` `0ede751918aaf1fb08e4f122e070a289b6202d6c`. Main includes the trusted manual evaluation workflow from #86. GitHub confirmed that the PR has no merge conflicts. The prior approvals reference `3440aa28`; the updated head needs its own review evidence.

The runtime TXT and reference YAML reserve ASCII parentheses for citations to evidence IDs actually sent and use `(ev-a)` as a format example. Ordinary parentheticals use commas, dashes or full-width parentheses. The existing B tests require the two prompt bodies to match byte for byte and retain six lines. Both prompt files were updated together after the initial TXT-only edit exposed that requirement. The approved #84 tests and plans remain byte-identical.

The final offline scope covered 11 B/D and evaluator test files and passed all 484 tests. Repo Ruff, mypy, Schema, AI-use log and diff checks passed. The full offline suite was not rerun on this head. Product model calls were zero. The evaluation owner should use this exact head for the independent review containing the `Evaluation authorization:` record and the 18-call workflow run. Codex executed the synchronization and prompt edit. This round did not create an OpenCode session.

The first [CI run on this head](https://github.com/537Lab/PaperTrace/actions/runs/45593915077) passed static analysis, Schema and AI-use log. Gate 1 rejected the approval tied to the prior implementation SHA. Gate 4 reported missing evaluation evidence. Regression was still running at the initial check. Codex handed the confirmed SHA and offline results to the evaluation owner in the [PR comment](https://github.com/537Lab/PaperTrace/pull/85#issuecomment-7159600077).

## Implementation PR #85 at publication — November 25, 2026, 17:14 HKT

[PR #85](https://github.com/537Lab/PaperTrace/pull/85) is open against `main` at `3440aa28efeba4392301830d451924f5af26a2d5`. It supersedes #78 as the candidate for review. Review `6054358309` and review `6054380589` independently approved test PR #84 at `6fcf3b8ceb6dd490b1a7ca36ed994615f6e2ea21`. #85 inherits the two test files and two plans byte for byte. #76 and #84 remain open as test approval records.

The implementation retains #78's evidence compaction and checks `1 <= compress_at_tokens <= min(9000, max_input_tokens)` in the public B policy validator. The product and fixed-ID paths reject invalid policies before request capture or model invocation. On #85, 244 B/D offline tests passed. Ruff, mypy, Schema, AI-use log and diff checks passed. The [full offline log](INV07_Threshold_Team_Offline.txt) records 980 passed, 3 failed and 2 skipped. The same three failures reproduced on the base `38db05423956ac4b03b9f9c6ede8208b33e71e5e`. The isolated test runtime did not locate OpenCode for the two skipped workflow tests. Product model calls were zero.

OpenCode CLI v2.3.0 used `papertrace-build-B` with requested model `deepseek/deepseek-flash`. The supervised session `ses_dee11adddffeqYRlktXr1Zxjjo` ran at 16:59:20–16:59:39 HKT. The [submitted prompt](INV07_Threshold_OpenCode_Prompt_EN.txt), [event log](INV07_Threshold_OpenCode_Run.jsonl) and [private raw export](INV07_Threshold_OpenCode_Raw.json) are retained here. Raw SHA-256 `cd4e278889a88e39c0dcc01a8179f7cf9338b41c7c982001f393b52b5b19008d`. The repository disclosure preserves the original compaction entry and adds `BD-INV07-THRESHOLD-IMPL-20261125-01`.

The [remote CI run](https://github.com/537Lab/PaperTrace/actions/runs/45583164785) passed static analysis, Schema and AI-use log. GitHub reports no merge conflicts. Gate 1 is blocked by `independent-approve-missing` and Gate 4 by `missing-unique-semantic-evaluation-run`. Regression was still running. Request independent source review of #85. Once the trusted workflow reaches `main`, verify the updated base and head, replay affected offline checks, and give the evaluation owner the exact candidate SHA for the 18 live attempts. Independent ratings must correspond to that candidate. At this check, #82 was open with changes requested.

A separate prompt follow-up concerns D's citation parsing. Offline, `(small pilot)` produced the citation keys `small` and `pilot`, while `(ev-a)` produced `ev-a`. Review an explicit citation-only parentheses instruction in a separate semantic change. Rebind the prompt and evaluation evidence to the tested revision if the prompt changes.

## Prior implementation PR #78

[PR #78](https://github.com/537Lab/PaperTrace/pull/78) targets `main`. Current head is `dfb85bb95babbaab729b28be0704c56fc59d7dd7`, which merges `main` at `38db05423956ac4b03b9f9c6ede8208b33e71e5e` into the original implementation head `58d92940da54e399677f2315627e150783147b2e`. Codex resolved the sole conflict by preserving the complete main AI-use log and appending the two INV-07 entries. [Test PR #76](https://github.com/537Lab/PaperTrace/pull/76) remains open. The two approved files are byte-identical to `0b68c392442cf069f3dbfaf0c0ba3685221364d7`. The independent test reviews are `6053010862` and `6053017811`.

OpenCode CLI v2.3.0 used `papertrace-build-B` and `deepseek/deepseek-flash` in session `ses_dee879502ffeA6FnP7EgQQObdj` from 14:50:34 to 14:57:16 HKT on November 25, 2026. Codex supplied the approved scope, asked OpenCode to check the mandatory content budget and restrict citation candidates to retained evidence, ran offline verification, and published the PR. The repository AI-use log records both roles. The [raw export](INV07_Raw_Final.json) is private and has SHA-256 `24154dda45113bc3447c3e8691c4d9d811e364ed24f0659584d8f042b919fb42`. The [sanitized export](INV07_Sanitized_Final.json) is available for submission preparation and still needs human review and English annotations before packaging. The submitted prompts are [initial implementation](INV07_OpenCode_Implementation_Prompt_EN.txt) and [review revision](INV07_OpenCode_Implementation_Review_Prompt_EN.txt).

At the original implementation head, all 128 tests in the five-file B/D scope passed, including the 18 approved compaction cases. Ruff, mypy, schema, AI-log and diff checks passed. The [team offline replay](INV07_Offline_Final_Isolated_Tools.txt) reported 944 passed, 3 failed and 2 skipped. The same three failed test nodes reproduced on [main](INV07_Main_Failure_Comparison.txt). Provider-specific tokenization and context window validation remain outside this offline replay. Product model calls were zero.

At the synchronized head, 236 targeted B/D tests passed. The full team offline suite reported 972 passed, 3 failed and 2 skipped. The same three failing test nodes reproduced on the exact main parent. Ruff, mypy, schema, AI-use log and diff checks passed locally. No live model evaluation ran during this synchronization.

GitHub confirmed `MERGEABLE` for conflict status and `BLOCKED` for overall merge status. Static analysis, schema and AI disclosure passed. Gate 1 reports `independent-approve-missing` and Gate 4 reports `missing-unique-semantic-evaluation-run` in [the synchronized head's CI run](https://github.com/537Lab/PaperTrace/actions/runs/45574788099). Arrange an independent implementation review for the current head and coordinate evaluation evidence for that revision. Keep #76 open as the test approval record.

## Review finding on November 25, 2026

The colleague flagged a configurable threshold above 9,000. Codex reproduced it at `dfb85bb95babbaab729b28be0704c56fc59d7dd7` with the network-fenced QUAL-02 fixture and the real B gateway. For a synthetic two-record request counted at 9,000 tokens, a threshold of 9,000 sent one record and a threshold of 9,001 sent both. Each performed one simulated model attempt in both product and fixed-ID modes. The existing INV-07 and B evaluation boundary files passed all 33 tests in the same locked runtime. Real model calls were zero.

The proposed regression should exercise both entry modes. Check that a threshold of 9,001 with a 12,000 input cap is refused before capture and records zero attempts. Check that the threshold of 9,000 still crops a two-record request and that a smaller cap such as 8,500 keeps its tighter policy boundary. The proposed implementation enforces `1 <= compress_at_tokens <= min(COMPRESS_AT_TOKENS, max_input_tokens)` at B's public policy validation and uses the existing invalid-budget refusal. At this point the review had not created a test proposal or changed source.

PR #82 (the manual evaluation workflow) was open with changes requested when checked. This was the plan before #85 was opened. The current workflow and evaluation handoff are recorded at the top of this file. Gate 4 also requires independent scoring and valid evidence for that same head.

## Cumulative test proposal #84

[PR #84](https://github.com/537Lab/PaperTrace/pull/84) is open against `main` at `6fcf3b8ceb6dd490b1a7ca36ed994615f6e2ea21`. Independent review subsequently approved this exact head. It includes the exact approved #76 test and plan blobs, a new eight-case boundary test, a plan and an append-only disclosure. Codex prepared the test proposal without an OpenCode coding session. The new cases use the existing network-fenced fixture to cover 9,000, 9,001, 8,500 and 8,501 across product and fixed-ID modes.

On main `38db054`, the combined suite gave 14 passed and 12 expected failures. On #78 `dfb85bb9`, the same suite gave 24 passed and two expected failures at the 9,001 refusal assertions. Scoped Ruff, schema and AI-use log passed. The original #78 source diff passed an apply preflight against the test branch.

#85 was opened after #84 approval and implements the threshold guard while carrying forward #78. See the current section above for validation and the remaining gates.
