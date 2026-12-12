This cumulative test proposal exercises the real C review ledger through the proposed D-local `CReviewProjectionAdapter`. It preserves PR15's six approved test/fixture/plan blobs and adds fifteen C-to-D test items plus the design and truthful AI disclosures. There is no `src/` implementation or local OpenCode setup change.

Plan: docs/team/designs/module-D/20261121-d-c-integration-test-plan.md

The tests cover empty/absent ledgers, accepted/pending/excluded evidence, sequential reset using the same service/adapter, question and snapshot isolation, corrupt ledgers, and exact PermissionError/OSError propagation. C ledgers and contract identities are real; all material is synthetic. D imports resolve at execution time, so missing implementation does not interrupt collection. Refusal/generation-disabled behavior remains the existing slice-1 contract.

Independent local verification on exact cumulative test base `3f624b5b2f685cd0133291d97206176fe7daa290` and approved D source `3d536aa2382f3c4b803dd2b7caf0dd1fe95aed82`:

| Check | Source-free cumulative test base | Approved D source base |
|---|---|---|
| New tests |15 collected;15 missing-D prerequisite assertion failures |15 collected;2 passed/13 exact missing-adapter availability failures |
| Full offline |427 collected;360 passed/65 failed/2 skipped;0 errors |427 collected;411 passed/14 failed/2 skipped;0 errors |
| Paired baseline excluding new file |412 collected;360 passed/50 failed/2 skipped |412 collected;409 passed/1 failed/2 skipped |
| New-file Ruff |PASS |PASS |
| mypy |PASS,5 source files |PASS,10 source files |
| Schema with valid Git metadata |PASS |PASS |

All412 baseline node outcomes are unchanged in both paired comparisons. The remaining non-D baseline failure is local sandbox ps PermissionError; two skips concern the unavailable OpenCode executable. Neither is claimed fixed or equivalent to the unidentified remote regression failure. Adapter-mediated behavior and read-fault hooks are NOT_REACHED while the adapter is absent; the two passing controls do not establish integration success. Original56 D tests pass on the approved D source snapshot.

Candidate schema/AI-log/whitespace pass. Full static fails only on unchanged public `scripts/paperqa_smoke.py:37 I001`; the other seven static subchecks pass. Full upstream/live/real semantic evaluation, native OpenCode engine E2E and remote CI for this proposal have not run locally. AI/session identity limitations and one reported shell-assisted in-file rename are disclosed; no independent test approval is fabricated.

Request an independent reviewer who did not implement these tests to inspect and formally Approve the exact resulting head. This is a RED tests-only proposal: keep it open and do not merge. PR15 and PR19 also remain open and unmerged. A separately authorized adapter implementation must follow the newly approved test head and satisfy existing ancestry/blob/timing and applicable safety-ADR review requirements. No generation, release, freshness or concurrency implementation is included.

## Publication readback — 2026-11-23 HKT

Published exact head `f26e4fc2768de44da556b204295c2dfa2b94f10c`. CI run45045629455 confirms schema and AI-use-log PASS; semantic is NOT_REQUIRED, without an actual model evaluation. Test-approval is BLOCKED specifically by `test-proposal-only-do-not-merge-red-tests`, as expected for this open RED proposal. Static lint output matches the previously measured shared I001; the other seven static subchecks pass. Regression is still running at this snapshot; no final regression success is claimed. Independent exact-head review is pending. Keep PR15/19/20 open and unmerged.
