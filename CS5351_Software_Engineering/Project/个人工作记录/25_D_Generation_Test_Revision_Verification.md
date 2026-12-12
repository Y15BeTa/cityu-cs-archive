# Module D generation test revision — supervisor verification

Updated: 2026-11-23 03:43 HKT.
Disposition: **THE SIX FOCUSED REVISIONS ARE ACCEPTED AS LOCAL TEST DESIGN.**
Publication remains pending B-owner confirmation of citation syntax and reported-sent handling. This is not an independent GitHub Approve, not a claim that generation behavior passed, and not source authorization. No further OpenCode Plan or repeat of prompt24 is currently needed.

## Identity and scope

- Authoring tree: `/Users/user/Documents/CS5351/Project/PaperTrace-D-generation-tests`, branch `codex/d-generation-tests`, HEAD `3d536aa2382f3c4b803dd2b7caf0dd1fe95aed82`.
- Read-only B donor: `7a66e600d6238bd4fb6c89188c9f870ba403cbbb`, four exact source blobs.
- Test: 2188 lines, SHA256 `6d0a5157e706c23ca30fbad162adfd02d8a9c53a0691080ff4257ddc962dc8aa`.
- Design: 514 lines, SHA256 `9211090ad191ef104c38e9ff2da60b1b2572862549d5ce2ab776e221dddbc77c`.
- The 343 protected tracked files, four donor blobs and both local setup hashes match the setup manifest before and after supervisor checks. Index remains empty; only the two existing setup edits, four donor sources and two authored drafts are present in the delivery-tree status.
- Direct byte scans of the two untracked drafts found no trailing whitespace or tabs. `git diff --check` exited 0; it does not itself cover untracked drafts.
- Supervisor did not edit student tests/source, install dependencies, change permissions, or perform commit/push/PR/review/merge actions. No product-model/live/paid evaluation was invoked. Local verification outputs remain private.

## Six focused review items

1. **Two distinct aliases for one evidence: addressed.** The coordinator positive checks both b1/b2 mappings survive and the draft cited identity deduplicates to one. The crafted public-B result conversion separately checks both mappings. Original duplicate-key negatives remain.
2. **Real session identity: addressed in test instrumentation.** The fake aquery records actual PQASession references; the factory proxy records returned wrappers. Repeated-run assertions compare both object identities, retaining Docs/payload/count controls. These assertions remain NOT_REACHED because the real upstream import fails.
3. **Unknown/ambiguous partition: addressed.** Design defines disjoint resolved/unknown/ambiguous categories reconciled with raw extraction. The ambiguous control preserves original diagnostics; overlap and ambiguous-not-extracted negatives were added. No filtering into success is allowed.
4. **Actual upstream prerequisite: addressed.** Runtime `paperqa.types` import checks the needed API; transitive `ModuleNotFoundError(name="lmi")` remains visible. Three independently reproduced L2b failures are dependency blockers, not D behavior RED. No installation or global fake production module was introduced.
5. **Disconnected legacy spy: removed.** Both legacy prepare controls retain output, review-token and one-read checks. They no longer claim to measure an unconnected generation port.
6. **Publication stop and status timing: addressed.** Design explicitly retains supervisor/B-owner confirmation before freezing/publication; PR20 approval is scoped to C integration. The status sample now accounts for both authored drafts.

Diff against the previous reviewed test confirms these focused changes. Original 111 test node names are retained; exactly four new cases were added. Retained node identity does not imply unchanged assertions: the intentional corrections are documented above.

## Independent measurements

Existing interpreter: CPython 3.14.8 / pytest 9.2.0 / pydantic 2.14.3; socket-disabled configured pytest. No new environment.

| Check | Result |
| --- | --- |
| D19+B16 new file | 115 collected; 112 failed / 3 passed / 0 skipped; 0 errors |
| Old D tests | 56 collected; 0 failed / 56 passed / 0 skipped; 0 errors |
| D19+B16 full offline | 527 collected; 117 failed / 408 passed / 2 skipped; 0 errors |
| D19+B16 paired baseline | 412 collected; 5 failed / 405 passed / 2 skipped; 0 errors |
| Source-free PR20 + two revised drafts, new file | 115 collected; 114 failed / 1 passed / 0 skipped; 0 errors |
| Source-free full offline | 542 collected; 179 failed / 361 passed / 2 skipped; 0 errors |
| Source-free paired baseline | 427 collected; 65 failed / 360 passed / 2 skipped; 0 errors |

Assembled target failures: **92 missing generation + 17 missing b_gateway_adapter = 109 availability assertions; 3 missing-lmi runtime dependency failures**. Its 3 passes are two legacy controls plus the static instrument check. Proposed coordinator/adapter behavior remains NOT_REACHED.

Source-free target: 80 missing generation, 14 missing answer, 16 missing retrieval.gateway, 1 missing b_gateway_adapter, 3 lmi dependency failures and one static pass. Both bases collect all 115 cases with zero collection errors/skips.

The assembled baseline is 4 known local configuration-contract failures plus one `test_timeout_stops_owned_test_descendants` sandbox `ps` PermissionError. The author reported 4/406/2 without that environment-dependent failure; supervisor measured 5/405/2. This is a separate measured run, not a new generation defect or a fixed sandbox issue.

The source-free baseline has 64 existing missing-D prerequisite failures plus the same ps sandbox failure. All **412 assembled baseline nodes** and **427 source-free baseline nodes** have identical pass/fail/skip statuses in full versus paired runs. Exact new deltas: assembled **112 failed + 3 passed**, source-free **114 failed + 1 passed**. No existing test status regressed in either paired comparison.

New-file Ruff passes on both bases; targeted D+B/old-D Ruff passes. Full configured Ruff still fails only at existing `scripts/paperqa_smoke.py:37 I001`. Mypy passes for 14 source files. Schema passes with `remote_enforcement: NOT_DEPLOYED_OR_VERIFIED`; no inference of other gate or course-level PASS.

## Remaining work and concrete next step

1. Obtain B-owner confirmation of the proposed parenthesized citation grammar and whether reported sent IDs outside selected must return a shape error while preserving diagnostics. The previously observed B filtering probe established lost report visibility, not proof of text leakage. No owner response has been supplied for this review.
2. After those decisions, supervisor prepares the clean source-free tests-only publication candidate with factual AI disclosure and measured review evidence. If the owner decision changes expected behavior, adjust only the affected proposal under the existing scope and reverify it. Do not publish an unsettled contract.
3. Publish the precise reviewed test version when authorized, then obtain a different student's actual GitHub Approve on its exact head. A later source implementation needs its own authorization and must start from the approved test head, with `Test approval PR: #N`.
4. Missing lmi blocks reachable L2b execution and session assertions. It does not make RED test-proposal approval equivalent to passing integration. Dependency repair needs a separate concrete environment decision; no install is included here.
5. C→D PR20 test approval was already confirmed at the last remote check. Adapter source remains a separate scope. Usage/termination accounting, publication atomicity, real semantics and shared CI remain outstanding; they are not silently satisfied by these offline results.

No new GitHub refresh was performed in this turn. PR states and precise approvals in the progress log retain the 11/23 01:48 evidence timestamp.

## WeChat coordination draft (not sent)

> D 的 generation 测试修订已复核。请 B 侧确认引用是否按 (b1)/(b999) 解析，以及 reported sent 超出 selected 时是否报错并保留原报告；确认后我准备发布测试提案。

## Evidence and synchronization

- Runner and private XML/log/JSON results: `/private/tmp/d-generation-revision-review-d3kiquhj`.
- Exact detailed command results, node-status comparison and original/new case lists: `/private/tmp/d-generation-revision-review-d3kiquhj/results.json`.
- Source-free scratch snapshot is under that evidence root; it is not a published branch or PR.
- Runtime runner: `/private/tmp/d-generation-revision-verify.py`; last-result pointer `/private/tmp/d-generation-revision-latest.txt`.
- Tencent own D-row status/next blocks were updated and read back: `qIseKFkHvOtF8GtmQFN8La` / `OTDojvgkD2znfXsU9yDYnP`. Original parents remain the D cells; historical B coordination tail and C→D approval block are preserved.
- No WeChat message was sent. Shared AI-use log remains unchanged; authored disclosure is a proposal, not a record of an independent approval.
