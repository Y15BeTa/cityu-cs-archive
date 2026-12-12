# Module B PR #12 — exact-head review

Reviewed 2026-11-22 (HKT). This is a review report, not an OpenCode implementation prompt.

AI-assisted technical re-review of exact head `a79ace7c72d9e53d62d21e61491a41b75f55c7a4`, performed and submitted at the supervising student's request. **REQUEST CHANGES; do not merge PR #12 or test PR #9.** This records AI-assisted verification, not an independent student's manual inspection or Approve.

The previous three review items have corresponding fixes: the current PR/main diff has only the four B source files and B disclosure/verification documents; a concrete PaperQA2Adapter now exists; forged page-only excerpts are checked against controlled UTF-8 source bytes. These are improvements, but the new concrete path has remaining defects detailed in the five inline comments: unstable evidence identity, inaccurate final-sent reporting, unapplied generation policy, collapsed real failure categories, and four strict mypy errors.

**Independent checks performed:** the exact approved #9 test snapshot `1b9b5a0e6f6b6716de303b6de3891ed6a695f9f3` plus byte-identical four implementation files passed **50 tests in 1.41s**, with sockets disabled. B-source Ruff PASS. Configured source mypy FAIL (four errors). Additional socket-disabled synthetic probes reproduced the identity, final-serializer/sent-set, output-policy and timeout issues. The final-serializer probe executed the unchanged upstream serializer function in isolation with synthetic collaborators; it did not invoke real Docs or a provider. The author's reported real-Docs offline smoke was not rerun and is not represented as independent verification. No full upstream or live semantic run was performed locally.

**Separate acceptance blocker: reconcile the test-publication procedure with the adopted base verifier.** Current CI run `44919741896` stops test-approval at `test-pr-contains-non-test-or-non-plan-files`: #9 includes `artifacts/verification/` files outside the adopted verifier's test/plan allowlist. There are further independently checked mismatches: #12 was created at **2026-11-21 09:42:31 UTC**, before the current test head was approved at **13:47:20 UTC**; #9 head and this implementation head diverge (the approved test head is not an ancestor), and the implementation snapshot does not contain the approved test/plan blobs. The adopted verifier checks these after the first blocker. Thus a clean-main transplant plus a truthful approval note does not currently satisfy CI. The previous review's clean-main recommendation did not account for all these constraints; it must not be treated as a complete compatible delivery procedure. Have the workflow owners agree and review the exact publication/approval solution. Do not merge RED #9, backdate evidence, weaken tests/gates, or repeatedly rebase without a settled procedure.

**Latest-head CI actually read:** schema and AI-use-log PASS; static FAIL (lint and types, six other static checks PASS); semantic BLOCKED (`missing-unique-semantic-evaluation-run`); regression FAIL (team offline 355 passed/1 failed, runtime 1 passed, upstream 324 passed/82 failed/7 skipped/1 xfailed). This implementation-only CI does not execute the absent 50 B proposal tests; the combined local run above is separate evidence. Individual shared regression failures remain unresolved and are not all attributed to B.

D still needs a separately planned/approved generation collaborator before B-to-D offline integration. Its absence does not explain the B-internal defects above. Add/approve concrete-boundary regression tests, fix B, and request review on the next exact head. Keep both PRs open and unmerged.

## Inline findings

### [P1] Keep evidence identity independent of PaperQA Context.id

`src/papertrace/retrieval/service.py:363`

The concrete bridge assigns the upstream Context.id to locator.chunk_id. The shared canonical evidence hash includes the entire locator, while upstream Context.populate_id derives its ID from question plus advisory summary (src/paperqa/types.py:306-315). Consequently the same source bytes, excerpt and line range get different evidence_id values when only the summary/upstream ID changes. A socket-disabled probe through PaperQA2Adapter reproduced this with two recording Docs instances: both retrievals succeeded but the evidence IDs differed. Derive a stable chunk identity from immutable source/locator/parser provenance; retain Context.id only as upstream_context_id. Add concrete-bridge identity regressions before fixing the implementation.

### [P1] Report the final serialized evidence set, not the pre-serializer selection

`src/papertrace/retrieval/service.py:886`

sent_evidence_ids is reconstructed from selected instead of observing what Docs.aquery actually serialized. The concrete bridge retains the injected Settings serializer and relevance cutoff; upstream Settings.context_serializer can filter or replace contexts. With valid evidence_relevance_score_cutoff=11, the unchanged upstream serializer dropped every synthetic score-10 context, but this function still returned SUCCESS and a non-empty sent_evidence_ids. That makes the D release/audit input inaccurate. Capture the actual final serialized payload and alias set at the model boundary; refuse an empty final set before an answer call. Cover default/custom filtering and partial/empty sends, rather than assuming selected equals sent.

### [P1] Enforce the request policy at the concrete generation boundary

`src/papertrace/retrieval/service.py:695`

The sanitized GenerationPolicy is stored on this session, but _ask copies bridge-wide Settings and uses the bridge-wide model objects without checking/applying policy.provider, model, max_input_tokens or max_output_tokens. A diagnostic request with max_output_tokens=1 reached aquery with the injected llm_config max_tokens still 4096. Input cap/assembly is likewise not checked here. Numeric range validation alone does not bind the actual call to D's approved policy. Bind/validate the injected model identity and effective generation limits, enforce the final prompt budget at the agreed B/D boundary, and fail closed on policy/settings mismatch. Add recording-model tests that inspect the actual outbound configuration; no live provider call is needed.

### [P2] Preserve real bridge timeout and parse failure categories

`src/papertrace/retrieval/service.py:571`

PaperQA2Adapter lets exceptions from source decoding, aadd and aget_evidence escape; this blanket catch turns all of them into UPSTREAM_ERROR at aget_evidence and disables retryability. Only synthetic outcome.failure objects reach the category-aware path. A recording Docs.aget_evidence raising TimeoutError was returned as UPSTREAM_ERROR, not TIMEOUT. Normalize concrete bridge exceptions with the actual stage and approved bounded retry policy so real TIMEOUT/PARSE_ERROR/UPSTREAM_ERROR remain distinguishable. Cover concrete aadd and aget_evidence failures, not only fake outcome objects.

### [P2] Fix the new strict mypy failures before acceptance

`src/papertrace/retrieval/service.py:294`

Using the existing repository mypy runtime and unchanged mypy.ini on this exact source snapshot reproduces four errors in service.py:294 and :689 (no-any-return from the immediate coroutine driver), :342 (Any | None assigned to the earlier str dockey variable), and :537 (Any | None passed to dict[str,...].get). GitHub static-analysis also reports its types subgate FAIL. This is an implementation typing failure, not only tool unavailability or the inherited smoke-script Ruff issue. Correct the types without weakening strict settings, then rerun the configured source check.

## Private verification setup

Snapshots: `/private/tmp/papertrace-pr12-a79ace7-review-si353mf2`. `head` is the exact implementation; `approved-tests` is exact test head plus the four byte-identical B source files. Both are temporary diagnostic copies, not user branch edits.

Interpreter: `/Users/user/Documents/CS5351/Project/PaperTrace/.venv/bin/python`.

Commands: `-m pytest -c papertrace.pytest.ini -p no:cacheprovider test/offline/test_retrieval.py --tb=short` in the combined test snapshot; `-m ruff check --no-cache --config papertrace.ruff.toml src/papertrace/retrieval`; `-m mypy --config-file mypy.ini --cache-dir /private/tmp/pr12-review-types-a79ace7 src/papertrace` in the exact implementation snapshot. `PYTHONDONTWRITEBYTECODE=1` throughout.

Raw synthetic diagnostic observations: `/private/tmp/papertrace-pr12-a79ace7-review-si353mf2/diagnostic-observations.json`. No dependencies installed, source/tests edited in user repositories, product network/model calls, merges or student approvals.

GitHub publication verified at 2026-11-22 02:00 HKT: review `6007155751`, state `CHANGES_REQUESTED`, account `Y15BeTa`, exact commit `a79ace7c72d9e53d62d21e61491a41b75f55c7a4`, five inline comments. Review URL: https://github.com/537Lab/PaperTrace/pull/12#pullrequestreview-6007155751. Both #12 and #9 were read back open/unmerged after submission. This is AI-assisted technical review, not an independent student's manual Approve.
