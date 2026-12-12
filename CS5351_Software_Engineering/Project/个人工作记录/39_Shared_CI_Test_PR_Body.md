This test proposal defines bounded advisory diagnostics for the existing full-regression runner and failure-only transport of six qualified diagnostics files. It adds offline synthetic runner controls, collector/qualification/CLI contracts and static checks for the actual regression workflow; no runner, workflow or business implementation is included.

Scope: one new test file, one English design record and two appended AI-use disclosures in docs/ai-use-log.yaml. Both student-authored files are preserved exactly. Existing source, tests, fixtures, dependencies, ADRs and local permission setup are excluded. The twelve existing AI-use entries retain identical parsed values; the candidate has fourteen unique entries.

Plan: docs/team/designs/shared/20261123-regression-diagnostics-plan.md

Independent local verification of the exact clean candidate:
- New file: 71 items, 39 passing controls and 32 feature-availability failures; no new skips or collection errors.
- Full offline: 392 passed, 33 failed, 2 skipped (427 collected). Paired baseline excluding the new file:353 passed,1 failed,2 skipped (356 collected). Every356 old node outcome is identical; the difference is exactly the new71.
- The32 feature-availability failures are20 base-diagnostics marker,6 qualification-function,5 CLI and1 real-workflow missing referenced gate ID. They do not claim that collector, tamper injection, qualification or CLI behavior has executed.
- The one clean baseline failure is test_timeout_stops_owned_test_descendants at sandbox ps PermissionError; the two existing skips are unavailable OpenCode executable checks. The author's environment passes that ps node; neither result is claimed as a product fix.
- New/target Ruff, mypy5, schema, AI-use-log and whitespace checks pass. Full configured Ruff retains the unchanged scripts/paperqa_smoke.py:37 I001. Four local narrowed-setup assertion failures observed in authoring become passes when those supervisor-only configuration edits are excluded.

Static controls reject comment-only/wrong-root qualification, pre-gate/other-job/raw overlapping uploads, skipped gates and unsafe conditions. The upload contract explicitly uses failure() && !cancelled() with the actual gate failure and qualification success, and opts only the six literal .local paths into hidden-file transport. The CLI contract maps qualified/withheld/validation-error to0/1/2. These are test contracts, not GitHub Actions E2E or runtime implementation evidence.

Please have another student who did not implement these tests independently review and Approve the precise published test head. Keep this proposal open and unmerged while RED. The test-approval gate's test-proposal-only-do-not-merge-red-tests checkpoint is expected for a test proposal and must not be bypassed. It is separate from genuine independent test review.

After exact-head test approval, any protected runner/workflow implementation must use the approved test head as an ancestor, preserve approved test/plan blobs and receive separate scope authorization, applicable ADR/owner safety review and trusted-base adoption. The design identifies two old positional/workflow assertions requiring deliberate owner review in that later implementation; they are unchanged here.

Full upstream regression, product-model/live/real semantic evaluation, native-engine E2E, actual Actions upload and remote enforcement are NOT_RUN. This proposal does not resolve unknown historical regression root causes, approve implementation, imply merge readiness, or reuse PR21's review as approval. AI authorship and independent AI supervision are disclosed; neither is human GitHub approval.
