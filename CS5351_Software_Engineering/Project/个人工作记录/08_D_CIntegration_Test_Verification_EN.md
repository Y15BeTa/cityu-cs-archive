# Module D: revised C-to-D test proposal — supervisor verification

Verified on 2026-11-21, approximately 22:45–22:49 HKT. Private handoff report; do not publish local paths or raw private evidence.

## Conclusion

All four focused revisions requested in handoff 07 are present. No further test/design rewrite is requested by this review. This is AI-assisted content review and offline verification, not an independent student Approve, source implementation approval, merge approval, or proof that the missing adapter works.

The proposal is ready for publication planning. Publication and source implementation have not been authorized in this stage.

## Verified identities and scope

- Local branch `codex/d-c-integration-tests`, HEAD `0fa0d01e4d3ddf26ffdc8200f86c1f53e51e23a6`.
- Test `test/offline/test_answer_c_integration.py`: 682 lines; SHA256 `9349ddb8f1bb567acdfaa4bd4f4562d2ea7aa5352030eab92ec68b9aa9a48e65`.
- Design `docs/team/designs/module-D/20261121-d-c-integration-test-plan.md`: 215 lines; SHA256 `a77a1e3dceb3155bbe6e94f7ee9f24ca6a3ee1f265647170f2c7f011e55613ab`.
- No tracked src/ or previously approved test/fixture delta. Both proposal files remain untracked; no new commit was created.
- Native configuration SHA256 remains `1a177d6611bae8a9c08e3e7ea65adc809db4f4e6553d9b37ee21afd9ddd840cd`; manifest SHA256 remains `b7e9bef7b06255d0d2d02b3824dd67f3664cd13860834c3b2c83a0fab6a7a685`.
- Configuration changes remain local supervisor setup, excluded from the future test proposal.

## Focused review

1. The reset test constructs one adapter/service and reuses the service before and after a real C reset. It checks abstention, reason, empty sets/body and the actual reset token. Runtime execution beyond adapter availability remains blocked.
2. The four exact resolved module paths are checked before probing the adapter, using a root derived from the test file. Real C/D origin preflight passed in this run.
3. Q2 scope/revision/digest are compared with the actual C projection, without requiring an independent zero counter.
4. The design is in English and accurately labels the earlier results as PRE-REVISION. Its post-revision NOT_RUN label describes the coding-agent handoff; this later supervisor report records the actual rerun.

## Actual post-revision checks

Interpreter: existing Python 3.14.8 / pytest 9.2.0; commands ran from the test worktree with `PYTHONDONTWRITEBYTECODE=1`. The interpreter was `/Users/user/Documents/CS5351/Project/PaperTrace/.venv/bin/python` (private setup only).

| Interpreter arguments | Exit | Actual result |
| --- | --- | --- |
| `-m pytest -c papertrace.pytest.ini -p no:cacheprovider test/offline/test_answer_c_integration.py --tb=short --junitxml=/private/tmp/papertrace-d-c-revised-integration.xml` | 1 | 15 collected; 2 passed, 13 failed; no collection errors. All failures are explicit adapter-availability assertions after the exact missing module was recorded. |
| `-m pytest -c papertrace.pytest.ini -p no:cacheprovider test/offline --tb=short --junitxml=/private/tmp/papertrace-d-c-revised-offline.xml` | 1 | 404 collected; 386 passed, 16 failed, 2 skipped (pytest summary 53.11 s). Exact failure categories below. |
| `-m ruff check --no-cache --config papertrace.ruff.toml src/papertrace test/offline scripts` | 1 | Only unchanged `scripts/paperqa_smoke.py:37` I001. No new-test finding. |
| `-m mypy --config-file mypy.ini --cache-dir /private/tmp/papertrace-d-c-types-20261121 src/papertrace` | 0 | No issues in 10 source files. The new test is not in this type-check scope. |
| `scripts/gates.py --gate schema` | 0 | Schema PASS; other course gates NOT_RUN by this command. |
| `git diff --check` and file-hash checks | 0 | Whitespace and four file identities matched; no source changes. |

The 13 red tests do not mean adapter-mediated D assertions, sequential-reset behavior, or fault-injection assertions executed. Some real C/fixture setup ran; all 13 stop at `adapter_module()` before D integration behavior. No fake adapter was inserted to force behavior execution.

The two additional configuration failures are the approved local read exception conflicting with the old ask expectation. The other failure is the local sandbox rejecting `ps` with PermissionError errno 1. The two skipped workflow tests report that the OpenCode executable is absent. These are separate from expected missing-adapter RED.

## Exact failed nodes from the post-revision JUnit report

- `test.offline.test_answer_c_integration::test_adapter_returns_c_projection_for_the_requested_question` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_empty_or_absent_ledger_abstains_with_real_projection_token[absent-file]` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_empty_or_absent_ledger_abstains_with_real_projection_token[empty-existing-file]` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_one_accepted_decision_fails_closed_without_generation` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_only_accepted_evidence_enters_approved[all-excluded]` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_only_accepted_evidence_enters_approved[all-pending]` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_only_accepted_evidence_enters_approved[mixed]` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_reset_accepted_evidence_is_not_reused` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_acceptance_for_one_question_does_not_authorise_another` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_foreign_snapshot_request_raises_scope_mismatch_and_returns_no_draft` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_corrupt_ledger_propagates_review_ledger_corrupted_without_fallback` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_ledger_read_fault_propagates_the_same_exception_instance[PermissionError]` — missing adapter availability.
- `test.offline.test_answer_c_integration::test_ledger_read_fault_propagates_the_same_exception_instance[OSError]` — missing adapter availability.
- `test.offline.test_full_regression::test_timeout_stops_owned_test_descendants` — local sandbox denied ps.
- `test.offline.test_opencode_configuration::test_role_permissions_allow_owned_work_and_restrict_shared_or_sensitive_paths` — local configuration allow/ask mismatch.
- `test.offline.test_opencode_configuration::test_role_permissions_separate_course_manifest_from_engine_configuration` — local configuration allow/ask mismatch.

Full upstream regression, live/semantic calls and native OpenCode engine/tool E2E were NOT_RUN in this verification. Team offline tests are not a replacement for complete course acceptance.

## Fresh read-only GitHub snapshot

- Official authenticated REST API, queried around 22:46–22:49 HKT: main remains `6235c33d460b48d1ff11a10624d1bcd5919ea4f0`; PR #13 is open, draft, unmerged and mergeable with `unstable` status.
- PR #13 head is now `287a55ca12333133d5fa094d67b1e32cfbd4f148`, parent `0fa0d01e4d3ddf26ffdc8200f86c1f53e51e23a6`. The new commit changes only `docs/ai-use-log.yaml`, ADR-001, and the slice-1 delivery supplement; it does not change D source.
- ADR-001 now records `accepted-limited-scope` for current D slice 1, C-to-D projection and B-to-D generation boundary, explicitly excluding implementation PR approval, merging and real model calls. This report read the actual remote patch; it does not invent or expand the recorded human confirmation.
- PR #13 reviews endpoint returned an empty list. Latest-head checks: schema and ai-use-log SUCCESS; regression, static-analysis, test-approval and semantic-evaluation FAILURE. This run did not read their detailed failure logs; do not reuse the old head's failure reasons as current diagnosis.
- The separate local delivery worktree remains clean at 0fa0d01; it was not updated/reset to remote 287a55c. The test worktree likewise remains at 0fa0d01.

## Publication checkpoint and next action

1. Do not publish the current local branch directly against main: its committed ancestry/diff contains the previous unmerged D implementation and approved slice-1 files. main has C but no answer/ module. That would not be a test-only proposal.
2. Preferred sequence: finish the independent review and remaining gates of PR #13 using its current exact head, then recheck the merged main baseline and prepare a clean test-only branch containing this proposal plus genuinely required disclosure metadata. Preserve exact test/design blobs through later implementation approval.
3. If earlier dependent publication is explicitly requested, a clean main-based test proposal could disclose missing existing D imports as a dependency BLOCKED condition; it must not call that expected missing-adapter RED. This alternative was not prepared or authorized, and stacked gate support must not be assumed.
4. Before publication, preserve the actual OpenCode session and human interventions, prepare truthful AI-use disclosure with real required approvals fields, recheck the two-file identities/base, and obtain publication authorization. Never commit the local permission setup as proposal content.
5. After an independent student actually Approves the exact test commit, a separately authorized source stage may implement only the agreed thin adapter, with the applicable safety ADR and independent implementation review. AI review of this document is not that checkpoint.

No new Plan round or Build rewrite is needed now. No new group message was sent. A review request for the new tests should be sent only when their real PR link and exact commit exist.

## Follow-up: current-head CI diagnosis (2026-11-21 22:58 HKT)

This section supersedes the earlier snapshot's statement that detailed logs were not read. Official Actions job logs for run `44903397668`, exact head `287a55ca12333133d5fa094d67b1e32cfbd4f148`, were read without changing the PR or repository.

- Test approval: exit 2, `architecture-decision-reference-required`. The current PR body still says ADR applicability is pending and lacks the exact declaration `Architecture decision: docs/architecture/adr/001-architecture.md`. The limited applicability confirmation already exists in the head's ADR. The base verifier requires exactly one such declaration line, then checks independent current-head approval; fixing the declaration alone is not a gate PASS.
- Semantic: exit 2, `missing-unique-semantic-evaluation-run`; actual evidence and authorization remain required.
- Static: exit 1, only the lint subgate failed; seven other subgates passed. CI exposes output hashes, not the precise lint diagnostic. The previous local reproduction at 0fa0d01 found the shared I001; do not present that local reproduction as a fresh remote lint traceback.
- Regression: exit 1. Team offline 388 passed/1 failed; team runtime 1 passed; upstream 324 passed/82 failed/7 skipped/1 xfailed; 9 live cases pending, unauthorized and unexecuted. No collection/configuration errors or missing prior tests were reported. The output has inventories and aggregate outcomes, not failed-node assertions; individual attribution remains unresolved.

Immediate user action: do not send report 08 to OpenCode. Update the stale PR description and ADR declaration first, then obtain independent review of the current exact head. Keep the proposal files unchanged. Shared lint, regression diagnosis, semantic evidence and post-merge replay remain acceptance work. No source implementation, Git publication or PR mutation was performed in this follow-up.


## 2026-11-22 23:15 HKT — tests-only publication preflight (before revision18)

Student authorized continuing the next C-to-D preparation step after exact PR19
implementation approval. No business/test source was edited by Codex. The next
OpenCode handoff is [18_OpenCode_D_CIntegration_Publication_Preparation_EN.txt](18_OpenCode_D_CIntegration_Publication_Preparation_EN.txt), approved local Build-D
tests/design correction, not another Plan or adapter implementation.

Two clean Git-archive snapshots received the exact existing draft (test SHA256
9349ddb8f1bb567acdfaa4bd4f4562d2ea7aa5352030eab92ec68b9aa9a48e65;
design a77a1e3dceb3155bbe6e94f7ee9f24ca6a3ee1f265647170f2c7f011e55613ab).
Tests used the existing project interpreter, repository config and disabled sockets:

| Snapshot | Actual result |
|---|---|
| main6235c33 + draft | collection exit2: one ModuleNotFoundError for top-level papertrace.answer, no items collected |
| main6235c33 + draft | targeted Ruff exit1/I001 in the NEW test import block |
| approved-D19/3d536aa + draft | collection exit0/15 items; execution exit1/2 passed/13 availability assertion failures; adapter-mediated behavior/fault hooks NOT_REACHED |
| approved-D19/3d536aa + draft | targeted Ruff exit0/PASS |

The new-file I001 differs by source-present/source-absent import grouping. It is not
the old shared script I001. Current draft is therefore not ready for publication.
Revision18 requires runtime real-D imports, narrow missing-D versus missing-adapter
handling and unchanged15 tests/seven behavior groups, with dual-base verification.
No fake source/stub/skip/config suppression is allowed. Post-revision NOT_RUN.

Publication preparation will use a new cumulative tests-only branch from approved
PR15 head3f624b5 targeting main, retaining its six approved blobs and adding only
C-to-D tests/design and truthful AI disclosure. No D sources/PR19 implementation
history or local setup enter that proposal. This branch is PLANNED, not yet created.
A fresh independent exact test-head approval precedes a later source stage. Trusted
verifier lines440–474 require ancestry, post-approval source timestamps and unchanged
approved tests; do not directly reuse the earlier source commit as a later commit
or assume old source approval approves a new adapter. PR15/19 remain open/unmerged.

Existing authoring worktree HEAD0fa0d01 and both local setup files are unchanged:
opencode.jsonc SHA2561a177d6611bae8a9c08e3e7ea65adc809db4f4e6553d9b37ee21afd9ddd840cd;
permissions manifest b7e9bef7b06255d0d2d02b3824dd67f3664cd13860834c3b2c83a0fab6a7a685.
Raw evidence manifest: /private/tmp/d-c-publication-preflight-manifest.json.
No commit/push/PR creation/merge/product-model call/WeChat message in this step.
