# PaperTrace PR #36 and #39: authorized review results

Checked: 2026-11-23 22:11 HKT. Codex assisted the account holder with source/test review and used the authenticated `gh` CLI to submit the explicitly requested approval. This record does not claim that the student manually ran commands or that Codex independently verified the author's raw OpenCode transcript. The original request, available local command output, submission response, and GitHub readback are retained in [the private evidence record](20261123_PR36_PR39_Review_Evidence.json).

## External actions and readback

- PR #36 remains OPEN / unmerged at `30761595f632f1b324125394a06dfe1822842d74`. Its updated description now reports that exact HEAD. The existing Y15BeTa APPROVED review `6022853749` already covers that SHA; no duplicate review was submitted. Another reviewer's older Request Changes remains visible and was not dismissed. Shared CI is not fully passing.
- PR #39 remains OPEN / unmerged at `eb93b7f90cabe3d3c0a7ce433b6cd0b80875882a`. Codex submitted APPROVED review [6023108098](https://github.com/537Lab/PaperTrace/pull/39#pullrequestreview-6023108098) on Y15BeTa's explicit instruction, bound to that exact commit, at `2026-11-23T14:10:05Z`. Readback confirmed the review SHA and state. A new CI run was triggered and remains separate from this test-contract approval.

## Independent verification

The review inspected the three changed files: the shared-app plan, offline test proposal, and AI-use log. The original 14 test functions match the previously approved `e461d116` ASTs; only their availability helper changed, and three new test functions add 18 startup nodes. Targeted Ruff passes. With the project's pytest configuration and sockets disabled, 32 nodes collect without errors; all 32 fail at `IMPLEMENTATION_MISSING: papertrace.app`. These are expected availability failures, not executed business behavior.

A separate temporary snapshot combined the proposed tests with unchanged old PR #40 `app.py` at `9dcef59b66a7595871c6feeb0b2f98f1a49aac7e`. Result: 26 passed / 6 failed. Five failures detect fail-open behavior for absent/empty address, configuration read error, None config, and missing config. The remaining failure detects missing whitespace/case normalization. The review did not edit repository implementation, tests, plan, or configuration. The temporary overlay is solely a regression diagnostic, not a new implementation candidate.

Commands ran with the existing project virtual-environment interpreter in an extracted exact-commit archive:

```text
python -m ruff check --config papertrace.ruff.toml test/offline/test_app_entrypoint.py
python -m pytest -c papertrace.pytest.ini test/offline/test_app_entrypoint.py --collect-only -q
python -m pytest -c papertrace.pytest.ini test/offline/test_app_entrypoint.py -q --junitxml=<private-evidence-path>
```

## Permission decision and next action

Use the narrow-permission supervised OpenCode route. The reviewed exact-head `opencode.jsonc` grants no edit access to `src/papertrace/app.py`. The owner should explicitly adopt a task-specific configuration allowing source writes only to that exact file, and necessary read access to the frozen test/plan and A/E interfaces. Keep all other source writes, approved tests/plan, shared contracts, credentials, gates, CI, and governance protected. Limit verification commands to explicit offline commands. Record the configuration digest and genuine supervised session. This is a proposed owner action; no protected configuration was changed and no owner approval is invented.

No owner-approved alternative implementation exception was found in the reviewed PR, plan, or linked issue. An alternative needs an explicit owner decision and honest attribution, with the course OpenCode requirements checked. Tests-only approval does not itself grant native tool permissions.

Next minimal action for the author: after this approval, start a new implementation branch/PR from `eb93b7f9`, preserve approved test/plan blobs, and include `Test approval PR: #39`. The gate checks approval/publication/commit ordering, ancestry, and blob identity. Existing PR #40 predates the new approval. Seek a separate exact-HEAD implementation review. Real A/E assembly, Streamlit interaction/listener binding, B/C/D integration, and full CI are still separate acceptance work.

## Exact submitted PR #39 review

Approve the tests-only plan and contract in PR #39 at exact HEAD `eb93b7f90cabe3d3c0a7ce433b6cd0b80875882a`.

Independent AI-assisted re-review: targeted Ruff passes; pytest collects all 32 nodes without errors, and all 32 fail explicitly at `IMPLEMENTATION_MISSING: papertrace.app`, with no collection/runtime-environment errors. These are expected availability failures, not executed implementation behavior. All original 14 test functions are unchanged. The added 18 startup nodes cover 13 rejection cases, four explicit-loopback positive controls, and fresh import with Streamlit unavailable.

As a separate regression diagnostic, I combined the unchanged proposed tests with the old PR #40 app.py (`9dcef59b66a7595871c6feeb0b2f98f1a49aac7e`) only in a temporary snapshot: 26 passed and six failed. Five failures expose the prior fail-open cases (unset/empty address, configuration read error, missing/None config); the sixth detects missing trim/case normalization. No repository source, tests, plan, or protected configuration was edited by this review.

For the implementation workflow, use the narrow-permission OpenCode route. The exact-head opencode.jsonc currently provides no edit grant for src/papertrace/app.py. The project owner must explicitly adopt the protected configuration adjustment: scope source writes to that exact file, allow only necessary read access to the approved test/plan and A/E interfaces, and keep other sources, tests, contracts, credentials, gates, CI, and governance rules protected. Record the configuration identity and genuine supervised session. This tests-only approval does not itself change tool permissions. I found no recorded project-owner-approved alternative implementation exception in the reviewed PR, plan, or linked issue; an alternative must be explicitly documented by the responsible owners before use, with honest tool attribution and course requirements checked.

After this approval, start a new implementation branch/PR from eb93b7f9, preserve the approved test and plan blobs, and include the exact line `Test approval PR: #39`. The gate checks that the new implementation PR publication and implementation commit timestamps follow approval, plus ancestry and blob equality; the existing PR #40 predates this new approval. Obtain a separate review of the implementation HEAD. Actual A/E component integration, real Streamlit clicks/listener binding, B/C/D integration, and full CI remain separate acceptance work. Keep PR #39 OPEN and UNMERGED.

Submitted by Codex on the explicit instruction of account holder Y15BeTa. This records an authorized AI-assisted review and does not claim an independently verified raw authoring transcript or manual execution by the student.

