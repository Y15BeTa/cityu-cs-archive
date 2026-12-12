# PR #8 exact-head test approval refresh

Recorded: 2026-11-25 09:12 HKT

Approved as a tests-and-design proposal only, at exact commit 1506de96a8da396d2e6852c7abccd8a8ecde8b25. This review was requested by the supervising student and assisted by Codex; this review did not author or modify the E tests or implementation.

Verified the five-file scope: E tests, synthetic fixture, two repair plans and AI-use disclosure; no source, shared-contract, dependency or governance changes. The original 32-test and subsequent 75-test file contents remain byte-for-byte prefixes of the current test file. The trusted export-verifier and deterministic atomic-writer failure tests address the earlier review concerns. The additions cover recursive metadata validation, mutation/alias pollution before persistence, safe nested controls, export redaction with identity preservation and legitimate zero-review blocked histories.

Independent offline verification with sockets disabled:
- Exact proposal snapshot: 88 collected; 1 passed, 87 failed explicitly because papertrace.reports is absent; no collection errors or skips. Configured Ruff passes.
- The same exact tests against unchanged PR18 source a7f2fb458ce08079edc78065de00f7fdb79d3b13 (shared contracts verified byte-identical): 79 passed, 9 behavioral security failures, no errors or skips. Four failures reached the rejecting writer sentinel; five failed to reject unsafe metadata. All original 75 cases pass in this behavioral run.

The historical dismissal event is confirmed; it concerns review 6011616407 at the prior 9b6629b test revision. The existing approval 6016561587 at this current HEAD remains APPROVED. This is a fresh exact-head test approval following that event.

Keep PR #8 OPEN and unmerged. This approval permits the separately scoped E implementation to be submitted for review; it does not approve that implementation, authorize merging, waive the existing CI failures, or claim complete regression/real-model evaluation. Full offline/upstream regression and product-model calls were not run in this review. The new inherited implementation must preserve these exact approved tests and be reviewed at its own final SHA.

Actual GitHub submission: review 6050021104, APPROVED, commit 1506de96a8da396d2e6852c7abccd8a8ecde8b25, submitted 2026-11-25T01:11:14Z. Readback confirms reviewer Y15BeTa, OPEN, unmerged, same HEAD.

Private evidence: [20261125_PR8_Approval_Refresh_Evidence.json](20261125_PR8_Approval_Refresh_Evidence.json). Existing local tool versions:

```text
3.14.8 (main, Oct  9 2026, 15:11:09) [Clang 22.1.3 ]
pytest 9.2.0
pydantic 2.14.3
ruff 0.17.5
pytest-socket 0.8.1
```
