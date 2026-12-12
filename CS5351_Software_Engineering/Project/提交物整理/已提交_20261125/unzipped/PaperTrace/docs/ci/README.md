# Six Gates, Execution Entry Points, and Limits

See this semester's Project Requirement Sheet, p10. D4 on p6 requires the complete set of prior tests. The implementation is `scripts/gates.py`. See [prior approval](test-approval.md), [real semantic evaluation](../../test/evaluation/README.md), and [full regression](full-regression.md).

| Gate | Executable checks | Limits |
|---|---|---|
| test-approval | Native GitHub test proposal and implementation PRs, independent review, SHAs and blobs, server timestamps, security ADR and human review | BLOCKED without genuine student approval |
| static | Ruff and mypy, locked dependency closure, pinned upstream, AST/API contracts, sensitive-data heuristics, actual OpenCode config | Static PASS provides neither security certification nor runtime sandboxing |
| schema | Actual JSON Schema, unique IDs, invariant ==0, traceable sources, and no external refs | Does not establish that business fit criteria are implemented |
| semantic | Product AI changes as trigger, GitHub artifact, genuine authorization, item-level scoring, and original thresholds | NOT_REQUIRED for inapplicable changes. Mocks do not establish quality |
| regression | Full collection and execution from three sources, base node inventory, live authorization, and rejection of skip/xfail/xpass | Initialization never qualifies as full |
| ai-log | Genuine new disclosure content since base. Changing IDs alone or deleting old records is prohibited | Content authenticity still requires human review |

```sh
.venv/bin/python scripts/gates.py --gate schema --base <previous-full-40-character-SHA>
.venv/bin/python scripts/gates.py --gate static --scope full --base <baseSHA>
.venv/bin/python scripts/gates.py --gate all --scope full --base <baseSHA> --head <headSHA> --pr-number <PR-number> --runtime-python <runtime-interpreter> --upstream-python <upstream-interpreter>
```

Replace the placeholders. Omitting `--head` checks the actual worktree. If supplied, execution inputs must match that head. A non-ancestor base yields BLOCKED with a prompt to synchronize the branch. Local module development may continue. Exit code 0 means all selected checks PASS or genuinely do not apply, 1 means FAIL, and 2 means BLOCKED by evidence, authorization, or environment. `all` no longer hard-codes failure and retains every unmet check.

## CI Trust and Initial Adoption

Six stable jobs verify the candidate `target` from a `.control` checkout of the exact base during PR and review events. Pushes to main and manual checks of main use the control program merged into main. Metadata gates recover the original PR base and head from the actual merge record and reverify its approval. Direct pushes and missing provenance cannot pass on that basis. Static, Schema, regression, and disclosure checks examine the new main. The read-only GitHub token goes only to metadata verification, and target tests run without it. The workflow does not use pull_request_target. PR and review events and pushes to main trigger checks. Feature branch pushes no longer duplicate PR runs. Regression runs the actual OpenCode sandbox tests on a macOS runner using the verified available `@opencode/cli@2.0.12`. This consumes existing Actions quota without activating a new plan or automatically purchasing quota. The target tests' socket guard provides no OS isolation.

PRs can still change the workflow itself. Loading scripts from base does not make protection impossible to bypass. The private repository's branch protection API currently returns 403. Visible Actions results do not establish that required checks are enforced. The simplest route is independent human PR review. Students or instructors should verify their actual Education Pro or Team benefits before enabling protection, reading back the settings, and testing real violating and compliant cases.

The first fix PR has the old verifier at its base, so the new code cannot approve itself. Missing genuine prior approval, model evidence, and full upstream results remain recorded. Only after human review and adoption will this version serve as the base verifier for future PRs. Do not fabricate retrospective approval. The agent does not merge main in this round. See [one-time adoption](minimal-gates.md#pr-1-one-time-initial-adoption-bootstrap) for limited human checks, approval, and the first merge. Genuine red checks must stand unless there is evidence that the course allows proceeding.

See [Report Section 9](../../Report.md#9-governance-integrity-and-honest-limitations) for dated hosted gate results and branch protection evidence.
