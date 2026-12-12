# Module D generation test preparation — supervisor review

Updated: 2026-11-23 02:18 HKT.
Disposition: **LOCAL TEST DRAFT REVIEWED — FOCUSED REVISION REQUIRED; NOT READY FOR PUBLICATION.**
Next: send [24 — focused Build-D revision](24_OpenCode_D_Generation_Test_Revision_EN.txt) in the same prepared checkout. Existing two-file authorization covers this revision; no new Plan/source authorization.

## Reviewed identities and scope

- Authoring checkout: `/Users/user/Documents/CS5351/Project/PaperTrace-D-generation-tests`, branch `codex/d-generation-tests`, D19 HEAD `3d536aa2382f3c4b803dd2b7caf0dd1fe95aed82`.
- Test: 2,052 lines; SHA256 `faf842614491ad730d38f538c3a9fada09854c888c77621c7ba02e5c749c3132`.
- Design: 435 lines; SHA256 `4f03070c6d96f70527564808ce1a53683ba3b6c843b2b883433208a90fd0dc41`.
- All 343 protected tracked files, four exact B16 donor source blobs and two local setup hashes match the setup manifest. No product/test/permission edits by the supervisor.
- The draft does not change any source, approved prior test, fixture, contract, shared log, CI, dependency or export. No commit/push/PR/review/merge/model action performed.
- Direct whitespace/tab scans of both untracked files: no findings. New-file Ruff independently PASS.

## Independent measurements this round

| Snapshot/check | Actual result |
| --- | --- |
| D19+B16 authoring snapshot, new file | 111 cases; 108 failed / 3 passed; 0 collection errors/skips |
| Availability grouping | 89 missing generation module + 19 missing b_gateway_adapter module |
| Source-free PR20 snapshot plus unchanged two new files | 111 cases; 110 failed / 1 static pass; 0 collection errors/skips |
| Source-free grouping | 77 missing generation; 14 missing answer; 18 missing retrieval.gateway; 1 missing b_gateway_adapter |
| Actual `import paperqa.types`, sockets disabled | Runtime dependency failure: `ModuleNotFoundError: No module named 'lmi'`. The diagnostic wrapper reported this exception; package discovery alone had not detected it |
| Real approved B16 Gateway + observing fake factory | Returned only selected ID after fake output reported selected + unselected IDs; factory.create invoked once; no product model invoked |

The 3 assembled passes are two legacy output/read controls and one static instrument check. No proposed generation/coordinator behavior or L2b bridge execution was reached. The independent actual-import probe establishes an additional L2b dependency blocker; it does not rewrite the observed 108 availability failures into behavioral failures.

Author-reported full/paired results (not rerun this review, because the draft needs revision): 523 collected, 112 failed / 409 passed / 2 skipped; paired 412 collected, 4 failed / 406 passed / 2 skipped. Author reports old D56, targeted Ruff, mypy14 and schema passing; full Ruff only shared I001. Earlier supervisor setup results were 405/5/2 with a sandbox ps failure; that environment-dependent node is not claimed fixed.

Evidence:
- `/private/tmp/d-generation-new-supervisor.xml`
- `/private/tmp/d-generation-sourcefree-supervisor.xml`
- `/private/tmp/d-generation-sourcefree-supervisor.json`
- `/private/tmp/d-generation-sourcefree-supervisor.log`
- `/private/tmp/d-generation-review-summary.json`
- `/private/tmp/d-generation-b-filter-probe.json`
- Original source/setup manifest: `/private/tmp/d-generation-setup-manifest.json`.

## Focused findings

1. **Missing required positive control.** The only b2 references are parser tables. No end-to-end control has two distinct alias keys mapped to the same sent evidence, with one deduplicated cited ID. That was explicitly required by prompt22 clarification 6. Add a valid control reaching coordinator behavior and explicit B-result conversion; preserve duplicate-key negatives.
2. **Fresh-session claim exceeds observations.** The recorder stores docs_name/ids/text/question but not the actual session. Distinct Docs objects do not prove distinct PQASession objects; a reused session can satisfy current assertions. Record actual session references at the fake aquery boundary and compare identity across two runs. Record the actual factory-returned B session wrappers if claiming their freshness.
3. **Unknown/ambiguous definition is inconsistent.** Design defines raw_unknown_keys as all D-extracted keys absent from aliases; RESULT_CASES ambiguous-key has raw (b7), no alias, ambiguous b7, yet expects raw_unknown_keys=(). Reconcile using explicitly disjoint resolved/unknown/ambiguous key categories, retain ambiguous keys in result diagnostics, and test inconsistent/overlapping categories. Do not silently remove unknown/ambiguous data to produce success.
4. **L2b prerequisite is underchecked.** find_spec(paperqa) succeeds while actual import paperqa.types fails for missing lmi. Check actual imports at runtime; keep unexpected transitive import exceptions visible and classify them as environment/dependency blockers. Do not install dependencies or globally fake production modules. Correct presence/reachability claims and record this separate supervisor observation.
5. **Legacy port spy is disconnected.** GN-D-09 creates RecordingPort but never injects it into AnswerService. Its empty requests list is vacuous evidence. Preserve both legacy output and projection-read controls; remove the disconnected spy/claim. Report only reached observations.
6. **Publication stop must be explicit.** Citation grammar is still unconfirmed with B; the real Gateway filters reported sent metadata before D sees it. The next-step section must retain owner confirmation and supervisor verification before publication/freeze. These are not resolved by successful local collection or PR20 approval.

## B-owner draft (student sends; not sent)

> D 的 generation 测试初稿已完成。请 B 侧确认引用按 (b1)/(b999) 解析，以及越界 sent 是否改为报错、保留诊断，避免静默过滤；确认后再冻结测试版本。目前仅离线测试，未接真实模型。

The sent probe demonstrates lost diagnostic visibility, not proof that unapproved text was actually sent. No B source or shared contract was changed. Usage/accounting/termination evidence remains unavailable and is not treated as zero.

## Stop and handoff

Run **24** with `papertrace-build-D` in the same authoring checkout. Revise only the existing new test/design files, retain the original substantive assertions and all prior approved files. Then return measured results for supervisor review. Full paired/two-base verification and clean tests-only publication occur after this revision and B-owner confirmation; no source implementation is authorized.

