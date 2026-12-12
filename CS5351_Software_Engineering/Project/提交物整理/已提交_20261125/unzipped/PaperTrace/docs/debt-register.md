# Technical Debt Register (D4)

These entries document known gaps. No production incidents are recorded here. These entries were open in the reference snapshot. Closure requires supporting test and approval evidence.

## Initialization baseline

| ID / category | Debt | Responsible function / closure criteria |
|---|---|---|
| DEBT-01 evaluation debt | No verified connection to a real model or semantic baseline | B/D must obtain approval for the provider, model, papers, and budget and record actual fixed-set evaluation and usage receipts |
| DEBT-02 guardrail debt | GitHub protections and trusted pre-implementation test approval have yet to be deployed | Team or authorized administrator must read back the rules and verify failing PRs for all six categories alongside a valid control |
| DEBT-03 hidden dependencies | All 261 packages from the pinned uv.lock were installed. The 377 base/current nodes were collected, but full network-disabled execution had failures or timeouts, and 9 live cases were unauthorized | B/D must preserve the original tests and complete the entire prior regression suite after securing authorization for real API data and costs. The 250 offline tests must not be reported as the full suite |
| DEBT-04 prompt rot | Runtime prompts are initial architecture-contract drafts and lack actual quality validation | D must use actual controls and thresholds and rerun evaluation after each model or prompt change |
| DEBT-05 hallucinated dependencies | Prevent agents from adding nonexistent libraries or libraries with unknown licenses | Each module must verify exact pins, official sources, and licenses before use |
| DEBT-06 untouchable code | The upstream freeze permits necessary fixes through the exception process | B must provide evidence and use a minimal ADR, attribution, human review, and regression checks. A rewrite is not the default |
| DEBT-07 agent-induced bloat | The five modules have yet to be implemented and general-purpose framework growth must be prevented | Each module should use a minimal vertical slice without redundant layers, subject to review |
| DEBT-08 human/cognitive debt | Students have yet to approve this round's contracts, architecture, and suitability of the initialization tools | The team must explain inputs, authorization, and failure paths for each module and genuinely approve the plans |

## Status as of 2026-11-25 closeout

| ID | Closeout status |
|---|---|
| DEBT-01 | **Closed on the fixed synthetic benchmark.** [Run `45636309243`](https://github.com/537Lab/PaperTrace/actions/runs/45636309243) passed 54/54 rubric items and all six Gate 4 thresholds. The `papertrace-semantic` artifact `15036970521` contains the report with SHA-256 `7d0aa67cfcc80b7c6981c613877f9e5e670e17fa68d0cbaa6e436c3526ec793e`. [PR #85](https://github.com/537Lab/PaperTrace/pull/85) was squash-merged into `main` at `c5cf4e847ac0dd56bd8a08901b24a28e1ac9f199`. Arbitrary production corpora remain outside the verified scope. |
| DEBT-02 | **Protection restored with five of six required checks.** The required checks are `test-approval`, `static-analysis`, `schema`, `ai-use-log`, and `semantic-evaluation`. The [final protection readback](../evidence/main_branch_protection_final_5of6_20261125.json) confirms `strict: true`, `required_approving_review_count: 1`, and `dismiss_stale_reviews: true`. The merge sequence used zero `--admin` bypass. `regression` remains non-blocking because 82 socket-dependent tests in the frozen upstream suite fail under `--disable-socket`. |
| DEBT-03 | **Team offline coverage complete.** The full team offline inventory reached 1,109 tests across the initialization and runtime locks. The 82 network-dependent tests from the frozen upstream suite remain in the regression inventory under baseline governance. |
| DEBT-07 | **Closed / Implemented.** All five modules A–E are implemented and merged into `main`. The Module D panel remains standalone at the shared `app.py` integration boundary. |
| DEBT-08 | **Approval loop complete.** ADR-001 was approved within its recorded scope, ADR-003 was accepted and implemented, and all five team members completed the supervised OpenCode approval loop. |
