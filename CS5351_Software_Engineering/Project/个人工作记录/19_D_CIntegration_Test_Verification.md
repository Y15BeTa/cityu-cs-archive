# D C-to-D test proposal — supervisor verification and frozen publication candidate

Updated: 2026-11-23 00:48 HKT. Publication authorized and completed: [PR #20](https://github.com/537Lab/PaperTrace/pull/20), exact head `f26e4fc2768de44da556b204295c2dfa2b94f10c`, open/non-Draft/unmerged. The committed tree matches the frozen candidate; no test/source edit was made during publication. Independent test approval remains pending. PR15/19 remain open/unmerged. OpenCode authorship and prior verification limitations are unchanged.

## Authoring identity and scope

- Authoring checkout: `/Users/user/Documents/CS5351/Project/PaperTrace-D-c-integration-tests`,
  HEAD0fa0d01. Only its two existing untracked test/design files changed in OpenCode;
  both original local configuration hashes remain unchanged. No tracked src/test diff.
- Test:770 lines; SHA256 `9c7e4f5c6226d8348e9155c2f222b3810d2194e904ff2f324d709f20050635d6`.
- Author design:338 lines; SHA256 `5f22743fb1e4cac80f052d4979398b65a171ce6099c3ac548830c94dc1de7881`.
- Eleven test function names and three parameterizations are unchanged from the
  prior draft (15 collected items). Nine behavior-function assertion counts match;
  preflight's redundant saved-path equality was replaced by real runtime module checks.
- Review confirms only two narrow ModuleNotFoundError handlers, exact C/D module
  origins before adapter probe, real exported D symbols rather than fallback stubs,
  and unchanged real-C ledgers, reset instance reuse, snapshot/question scopes,
  corruption and exact fault-injection assertions. No skip/xfail/noqa/config suppression.
- OpenCode reported a shell-assisted rename within the allowed test path. The
  candidate keeps that deviation disclosed; no native-denial bypass was reported,
  but complete native-engine/tool/session behavior was not independently audited.

## Measured post-revision verification

Existing project CPython3.14.8/pytest9.2.0; repository pytest/Ruff/mypy config;
disabled sockets; no installation, product model, live or real semantic call.

| Check | Source-free cumulative base3f624b5 | Approved source base3d536aa |
|---|---|---|
| New collection |15,exit0 |15,exit0 |
| New execution |15 failed,0 passed,0 errors |13 failed,2 passed,0 errors |
| Full collection |427,exit0 |427,exit0 |
| Full offline |65 failed/360 passed/2 skipped |14 failed/411 passed/2 skipped |
| Paired baseline |50 failed/360 passed/2 skipped,412 collected |1 failed/409 passed/2 skipped,412 collected |
| Targeted Ruff |PASS |PASS |
| Full Ruff |Only public paperqa_smoke.py:37 I001 |Same finding |
| mypy |PASS,5 source files |PASS,10 source files |
| Schema with Git metadata |PASS in real candidate |PASS in snapshot after metadata preparation |

Source-free new failures are15 exact missing-D prerequisite assertions. Its
baseline50 failures are32 old-D missing-D +17 token missing-D +1 sandbox ps failure.
Approved-D new failures are13 exact missing-adapter availability assertions;13
behavior paths and read-fault hooks NOT_REACHED. Existing56 D tests pass. The one
paired baseline failure is test_timeout_stops_owned_test_descendants at ps with
PermissionError. Two skipped executable checks remain skips. Paired JUnit comparison
finds all412 prior node statuses unchanged; the only added nodes are the15 new items.

Initial schema attempts in plain Git archives exited1/ValueError due absent Git
metadata, before schema execution. Correct real Git context resolved this without
source/config/gate changes. These attempts remain in raw evidence, not hidden as PASS.
The source-free candidate schema and ai-log subsequently pass. Candidate full static
has only lint FAIL and seven other PASS subchecks. This is scoped local evidence;
remote regression/semantic and full course readiness are separate.

## Frozen candidate (pre-publication snapshot)

- Checkout: `/Users/user/Documents/CS5351/Project/PaperTrace-D-c-integration-proposal`.
- Branch: codex/d-c-integration-test-proposal; HEAD remains approved test3f624b5.
- Target main freshly verified6235c33; PR15 and PR19 open/unmerged, head unchanged.
- Three delta paths: new integration test; new design (author text plus dated
  supervisor verification); append-only docs/ai-use-log.yaml (17 previous entries
  semantically unchanged,2 truthful disclosures appended; no fabricated approvals).
- All six previously approved test/fixture/plan blobs match3f624b5 exactly. Cumulative
  diff to main is9 allowed test/plan/log paths, no src/ or local configuration.
- Real index remains empty. Temporary-index tree/patch were frozen without a commit;
  exact patch application/reversal round-trip and whitespace checks pass.

Candidate tree: `74ac66363a2f925ae23f982d10b37ac97a449773`. Patch SHA256: `65ffe0c455d42f0549690956988ebeb67295230138986a8e262f286400822b36`.

| Candidate file | SHA256 |
|---|---|
| docs/ai-use-log.yaml | `c0172c26f799beb8d9fa1d3f603165788c06536dcf9ea08b5e08242540e648b0` |
| docs/team/designs/module-D/20261121-d-c-integration-test-plan.md | `d3b8e088075f4aaa565876691e8e2f70ada9ecf82dd0a402bd21c08c0c97f321` |
| test/offline/test_answer_c_integration.py | `9c7e4f5c6226d8348e9155c2f222b3810d2194e904ff2f324d709f20050635d6` |

[Candidate patch](19_D_CIntegration_Test_Candidate.patch).
[Prepared PR body](19_D_CIntegration_Test_PR_Body.md).
Candidate gates/raw evidence: `/private/tmp/d-c-revision18-candidate-manifest.json`;
dual-base results: `/private/tmp/d-c-revision18-verify-manifest.json` and its root's
JUnit/logs/paired-analysis.json. Initial raw artifacts are private, not PR contents.

## Publication and remote readback

- Commit `f26e4fc2768de44da556b204295c2dfa2b94f10c`; normal push of `codex/d-c-integration-test-proposal`; PR20 targeting main6235c33. API readback confirms OPEN, non-Draft, unmerged,9 allowed cumulative paths and no source/configuration. All6 protected PR15 non-log blobs match exactly. Working tree/index clean and upstream matches.
- Committed tree `74ac66363a2f925ae23f982d10b37ac97a449773`, identical to frozen manifest. Candidate patch and authored test bytes unchanged.
- Run45045629455: schema/AI-log PASS; semantic NOT_REQUIRED (no actual evaluation); test-approval BLOCKED with `test-proposal-only-do-not-merge-red-tests`; static lint FAIL with output SHA409a1e34 matching the measured shared I001,7 other subchecks PASS. Regression is still running at this snapshot, no final outcome claimed.
- Remote identity evidence: `/private/tmp/d-c-publication-pr20.json`; quick CI job/log snapshot: `/private/tmp/d-c-pr20-ci.json` and `/private/tmp/pr20-*.log`.
- Tencent own D row4 blocks updated and read back with expected parents; B historical coordination note preserved. No WeChat message sent, no review fabricated, no merge/force-push/model call.

## Next checkpoint

Ask another student who did not implement these tests to independently review and formally Approve exact PR20 head `f26e4fc2768de44da556b204295c2dfa2b94f10c`. Keep PR15/19/20 open/unmerged. Afterwards prepare a separately authorized adapter source stage with applicable ADR and exact implementation-head review. No adapter/generation implementation or repeated OpenCode Plan is authorized by this publication. Regression/complete upstream and course acceptance remain separate.

## Later remote result — 2026-11-23 01:12 HKT

PR20 remains exact f26e4fc and has no Review at this readback. Its regression job
137279493570 completed FAIL: team-offline reports 362 passed/65 failed, no
collection errors; team-runtime 1 passed; upstream reports 324 passed/82 failed/
7 skipped/1 xfailed. The upstream collected inventory contains377 node IDs while
its outcome summary totals414; these are retained as distinct report fields,
not reconciled or treated as proof of a common cause. Failure-node assertions
and artifact diagnostics are still required. These remote outcomes do not
replace the measured local paired baselines or prove integration behavior.
Raw log: /private/tmp/d-b-handoff-material/pr20-regression.log; parsed result:
/private/tmp/d-c-pr20-regression-result.json. This was read-only verification;
no code/test edit or rerun, no new approval or merge. Current task status and
next generation planning step are maintained in 进度日志.md.
