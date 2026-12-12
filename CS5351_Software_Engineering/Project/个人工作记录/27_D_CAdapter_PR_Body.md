D can now consume C's real review ledger through its existing projection port. The new CReviewProjectionAdapter delegates each read to ReviewLedger.projection(question_id), returns C's projection unchanged and propagates read/corruption errors without caching or an empty-approval fallback.

Test approval PR: #20

Architecture decision: docs/architecture/adr/001-architecture.md

Approved test head: f26e4fc2768de44da556b204295c2dfa2b94f10c; independent APPROVED Review 6013460068 by 537Lab. Implementation head: ab2df44c575536f9ef5991bc0dfb6bf42b34168c. This commit was created from that test head after its approval and preserves all eight approved test/fixture/plan blobs. The AI-use log is append-only. PR #15/#19/#20 remain open and unmerged; do not separately merge the test proposal.

Five existing answer sources, the limited-scope ADR and the token-implementation record restore exact PR19 head 3d536aa history. The new business change is c_adapter.py only. Historical disclosures are restored with unchanged parsed values; current OpenCode and supervisor disclosures are appended. Local restricted permission configuration is excluded.

Independent verification: C-to-D 15, existing D 56 and C 24 pass; target Ruff, mypy (11 files), schema and AI-log checks pass. The clean local publication snapshot has 424 passed/1 failed/2 skipped; its only failure is test_timeout_stops_owned_test_descendants at sandbox ps PermissionError. In the restricted authoring tree four additional configuration-contract expectations fail; they pass when the local setup is excluded. Exactly 13 adapter availability failures turn green; all other node states are unchanged. Full static retains only unchanged scripts/paperqa_smoke.py:37 I001; the other seven subchecks pass.

This Draft remains unmerged after independent source/safety approval of the exact head; remaining CI and merge conditions are still open. ADR-001 remains limited to its recorded scope. No generation, citation/budget policy, verify_current, publication or concurrent/atomic freshness guarantee is introduced. Full upstream, live/product-model/real semantic evaluation, native-engine E2E and this new implementation's remote CI are not run locally. Check the exact implementation head and post-merge test-PR replay before any eventual merge.

Implementation record: docs/team/designs/module-D/20261123-d-c-adapter-implementation.md. AI assistance is disclosed; AI review is not independent student approval.

Status update — 2026-11-23 06:31 HKT: exact implementation head ab2df44c575536f9ef5991bc0dfb6bf42b34168c received independent APPROVED source/security Review 6014854354 by 537Lab at 2026-11-22T22:26:32Z. Test approval has rerun successfully. This narrow adapter approval does not certify generation, release/freshness or complete CI acceptance.

Schema and AI-use-log pass. Static retains the shared Ruff I001; semantic lacks a unique real evaluation run and remains BLOCKED/NOT_RUN. Review-triggered run 45077741441 regression is still in progress at this snapshot. The earlier run 45075430367 has also been rerun; the captured diagnostic results below belong specifically to job 137371485693, rather than every attempt of that run.

Captured completed regression job 137371485693: team-offline 426 passed / 1 failed; team-runtime 1 passed; upstream native outcome fields 324 passed / 82 failed / 7 skipped / 1 xfailed, with 377 collected / 368 selected and 9 pending-live. There are no collection/configuration errors or missing prior nodes. These are report-event counters, not a verified count of distinct failing tests. No failure node/phase/assertion diagnostics or artifacts are exposed, so per-node attribution remains open. Do not equate the remote team failure with a local sandbox failure or classify all upstream failures as inherited.

Next: a read-only shared regression diagnostics plan, followed by separately reviewed tests-first shared-tooling work and trusted-base adoption. No shared CI change, real evaluator invocation or merge is authorized by this adapter approval. Keep this Draft and all referenced test PRs unmerged.
