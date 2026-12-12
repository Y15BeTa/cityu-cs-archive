# PR #31 exact-head E page test approval refresh

Recorded: 25 November 2026, 10:06 HKT.

APPROVE the test proposal at exact HEAD 8e4a4d743bf68eb3bd20f91e92f966561f6c2864.

Codex-assisted review requested by the supervising student; this review did not author the E tests or page implementation.

Verified:
- PR #65 was merged as f90db298fd6f2f550c2ae4bfa3a37631cc9c6ae0. The new test commit has both this main and prior approved test HEAD 7e70e139048f17cdcf5b04b95974ec360fa19552 as parents.
- The 117-case test file and page plan have exactly the same Git blobs as that prior test HEAD. Against current main, only test/offline/test_reports.py, the existing page plan and AI disclosure differ; no page implementation or protected source/configuration changes are included.
- All 37 main AI records and their complete byte prefix are retained, with three additional records and no duplicate IDs.
- Exact proposal replay with networking disabled: 89 PASS / 28 expected missing-page availability failures; no collection errors or skips. Scoped Ruff passed.
- Separate diagnostic composition using only the unchanged view.py and preview.py from #35 / 91338a42a3ec239fbf48c33b6dcd32de996af9f9: 117 E tests plus 32 entrypoint tests passed (149 total). All four core source blobs already match current main. Composed-source Ruff and Linux-target mypy passed (18 source files). This temporary composition is not code supplied by this test PR.

Keep #31 OPEN and UNMERGED. The retained plan documents historical preparation; current base and delivery sequencing are clarified in this PR. Approval covers this exact test revision. Publish the page inheritance as a separate implementation PR after this approval and obtain a fresh exact-head source review. Historical OpenCode provenance is not a new generation session. Full upstream regression, real provider evaluation, final publication transactions and full B/C/D application wiring are not established or waived by this review.

Actual GitHub review: 6050542598, APPROVED by Y15BeTa at 2026-11-25T02:04:35Z (10:04:35 HKT). Readback matches the exact commit, body and account. PR #31 remains OPEN and UNMERGED.

The initial diagnostic composition pytest invocation stopped before collection with a duplicate pytest-socket registration. The corrected invocation disabled plugin autoload and explicitly loaded the same networking-blocking plugin; all 149 cases passed. Both command receipts are retained. No implementation or assertion was changed.

Pre-review Gate 1 explicitly reports test-proposal-only-do-not-merge-red-tests. Approval-triggered checks retain the test-only failure; regression remains separately accountable. Current main f90db298 has five successful checks and a failed regression. No all-CI-green claim is made.

Evidence: [raw snapshots, commands, outputs and receipt](20261125_PR31_Approval_Refresh_Evidence.json).
