## What does this PR do, and which module owns it?

Module (circle one) — A / B / C / D / E. Does it touch shared contracts or CI? Yes / No.

<!--
This template turns the six blocking gates on course page 10 into an evidence checklist.
All six gates apply. Checking a box does not turn a BLOCKED gate into PASS.
See docs/ci/minimal-gates.md for the minimum implementation.
-->

## Evidence for the six gates

The rotating reviewer checks each item. Authors cannot approve their own PRs.

- [ ] **1 Prior test approval.** An independent test/plan PR received approval first. It may remain open and RED without merging. Link to it and provide its head SHA, approver, and approval time. Any changes to approved test files in the implementation PR require fresh approval.
  - Test PR ____ | Approver (different from this PR's author) ____ | Test tree SHA ____
  - If approval is missing, mark **BLOCKED**. Repository entries such as `approved: true` and local timestamps cannot substitute for approval.
- [ ] **2 Static analysis.** The `static-analysis` check succeeded. Attach the actual Ruff, mypy, and schema outputs. A full supply-chain audit remains outside this round's scope.
- [ ] **3 Requirements schema.** The `schema` check succeeded. For changes to `docs/req/requirements.yaml`, describe the corresponding fit criterion and trace updates.
- [ ] **4 Semantic evaluation.** Applies when the product prompt, model, or AI behavior changes. Attach the approved provider, model, call count and budget, the `docs/reviews/eval-*.json` report, the dataset SHA, and the independent reviewer's rationale for each rubric item.
  - Real calls and independent human scoring are required. Without them, mark **BLOCKED**. Fixed mock responses, skipped calls, and self-reported passes are insufficient.
- [ ] **5 Full prior regression.** Run the team offline, runtime, and upstream suites with zero skips. Attach the upstream `collect-only` inventory, JUnit output, version fingerprints, and the human review of before-and-after differences.
  - Mark **BLOCKED** if L2 is incomplete, any test is skipped, or baseline failures remain unresolved. The 170 passing tests cover only a subset.
- [ ] **6 AI-use log.** Add an authentic disclosure for code or prompt changes to `docs/ai-use-log.yaml`. The reviewer verifies its accuracy.

## Independent review

- Rotating reviewer (different from the author) ____ | Decision (approve / request changes) ____
- Location of the actual OpenCode session (D5) ____. Preserve the authentic session record and attribute initialization sessions to initialization.
- Known unfinished work or debt in `docs/debt-register.md` ____

## Remote enforcement at initialization

Branch protection and required checks were inactive because the free plan returned 403 for the private repository. The six CI checks ran and reported results, with no enforced merge block. Missing evidence yields BLOCKED. Contradictory evidence, quality failures, or test failures yield FAIL. Reviewers must verify the evidence above before merging.
