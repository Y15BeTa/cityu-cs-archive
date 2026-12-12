# D validated-token implementation — independent verification and publication candidate

Updated: 2026-11-22 22:48 HKT. This is a verification record, not a new OpenCode prompt.

The OpenCode-authored token fix has passed independent source review and targeted
checks. Codex did not modify business source or approved tests. The student authorized remote publication after reviewing this candidate. It is now
committed and pushed as PR #19 (Draft), exact head `3d536aa2382f3c4b803dd2b7caf0dd1fe95aed82`.
No merge or product-model invocation occurred. Do not resend instruction 16.

## Source review and protected files

- Working checkout: `/Users/user/Documents/CS5351/Project/PaperTrace-D-token-fix`; branch `codex/d-token-fix`; HEAD `3d536aa2382f3c4b803dd2b7caf0dd1fe95aed82` (parent is the approved test head).
- Main freshly rechecked: `6235c33d460b48d1ff11a10624d1bcd5919ea4f0`. PR15 is open/unmerged at the approved HEAD,
  with reviews 6012347031, 6012350096, 6012350518 on that exact commit.
- Five source files restore historical PR13 implementation. Only eligibility/service
  differ from the restored donor blobs: one frozen validated assessment and one
  validation path, unchanged public wrapper/decision fields/error checks, draft builder
  receives copied token values instead of a projection. No generation or adapter added.
- All six approved tests/fixtures/plans, three unchanged source blobs, restored limited
  ADR001 and both restricted setup hashes match preparation evidence. After exact eight-path staging, commit and push, the real index
  is empty and only the two pre-existing local setup files remain modified. Tests/source/config were not edited to turn checks green.
- Supervisor clarified only the new implementation record and appended AI disclosures:
  17 existing entries preserved + 3 historical PR13 entries restored + 2 current entries.
  Historical parsed values are unchanged; timestamps for current entries are recording
  times, not invented session starts. Raw OpenCode transcript is still separate D5 evidence.

## Independent measured checks

| Check | Result |
|---|---|
| New token regression | 23 passed |
| Original D tests | 33 passed |
| Restricted authoring checkout full offline | 412 collected; 3 failed / 407 passed / 2 skipped |
| Exact publication snapshot full offline | 412 collected; 1 failed / 409 passed / 2 skipped |
| Target Ruff / mypy | PASS / PASS, 10 files |
| Candidate schema / AI-log / whitespace | PASS / PASS (10 added entries vs main) / PASS |
| Full candidate static | FAIL solely lint: unchanged public scripts/paperqa_smoke.py:37 I001; other seven subchecks PASS |

The restricted checkout's three failed nodes are two local narrow-permission setup
expectations and sandbox `test_timeout_stops_owned_test_descendants` (ps PermissionError).
The candidate excludes local setup, so both configuration failures pass there; ps still
fails. The two skips are missing OpenCode executable checks. These are not token RED.
Exact JUnit comparison with the supervisor's pre-fix run finds only 12 token cases
changing failed→passed; no nodes were added/removed and no other status changed.
The coding session's ps node passed in its environment; this is preserved as a
different observation, not a repaired regression or contradiction hidden from review.

## Frozen publication candidate

Candidate patch: [17_D_ValidatedToken_Implementation_Candidate.patch](17_D_ValidatedToken_Implementation_Candidate.patch).
SHA256: `4719ea16351185b60bc1c068c6bff4432859853dd26c096a83961ce2edaa8283`. Candidate tree: `8f08051ce08fbef78da4c885cbbe81c9b129270c`.
Eight paths change relative to approved test HEAD; the cumulative PR diff to main
contains 14 paths because it inherits six approved test/fixture/plan paths unchanged.
Both local OpenCode setup files are excluded and match committed approved versions in
the snapshot. Existing authoring files and index were preserved.

| Candidate path | Git blob |
|---|---|
| `docs/ai-use-log.yaml` | `55be3437294ec5720d15fd56848913d12ada402f` |
| `docs/architecture/adr/001-architecture.md` | `96706609695b926382ba647ad6096b2978940812` |
| `docs/team/designs/module-D/20261122-d-validated-token-implementation.md` | `bff5adfd806b072b38e76e01782156e9162e4059` |
| `src/papertrace/answer/__init__.py` | `55e6db94ed3327d3472af387c5f85055026fcbc0` |
| `src/papertrace/answer/eligibility.py` | `11e62e9aee9614f15293b17cc5006cb6f017e012` |
| `src/papertrace/answer/errors.py` | `456a807399eb7ac1f89a1548915b0b6e1470f63e` |
| `src/papertrace/answer/model.py` | `87fa9c906d84661f94e353ce433afbe3aeb2b577` |
| `src/papertrace/answer/service.py` | `e83a054ecdff73824784b66d67e5f12048409baa` |

Private PR body: [17_D_ValidatedToken_PR_Body.md](17_D_ValidatedToken_PR_Body.md).
Proposed title: `fix(D): reuse validated projection tokens in slice-1 drafts`.
Published after explicit student authorization: committed only the eight candidate
paths on codex/d-token-fix, normal-pushed the branch, created and attached Draft
[PR #19](https://github.com/537Lab/PaperTrace/pull/19), then read back its exact head,
14-path cumulative diff, Draft/open/unmerged state, body and CI. Created at
2026-11-22 21:55:47 HKT, after all three test approvals. Commit tree matches the
frozen candidate exactly. Required body fields are now both present:
`Test approval PR: #15` and
`Architecture decision: docs/architecture/adr/001-architecture.md`.
Do not push old13, merge PR15, merge the new implementation, or call product models.
Independent formal exact-head reviews are now verified (see latest checkpoint below). Check automatic-test-PR-merged replay before considering any eventual merge.

## Evidence and synchronization

- Local raw tests: `/private/tmp/d-token-fix-after-{tokens,old-D,offline}.xml`;
  checks `/private/tmp/d-token-fix-after-checks.json`.
- Candidate snapshot: `/private/tmp/d-token-publication-candidate-e1dcwlth` (temporary, own repository/index,
  no new commit); full JUnit `/private/tmp/d-token-candidate-offline.xml`, checks
  `/private/tmp/d-token-candidate-checks.json`.
- Setup manifest `/private/tmp/d-token-fix-setup-manifest.json`; publication manifest
  `/private/tmp/d-token-fix-publication-manifest.json`. If temporary evidence is gone,
  revalidate from the frozen patch and recorded base instead of inventing a rerun.
- Tencent own D row updated/read back: status `dxnDft43b3kXDAlAb07CiG`, next
  `rh1nucFumH5OzNvnGw67Rd`, links `kiOBSybTwytI2PgBz3WSJx`; parent cells verified.
  Existing C→D block and B coordination note retained. No WeChat message sent.
- Remote implementation head is `3d536aa2382f3c4b803dd2b7caf0dd1fe95aed82`; PR15 remains
  open/unmerged and approvals were read only. PR13 was not edited. Local full
  upstream/live/real semantic/native-engine E2E remain not run; new remote regression is in progress.

## Remaining work

1. Publication and formal independent exact-head review are complete. Reviews
   6012760488/6012764069 by ziqilin669 bind head3d536aa. New remote test-approval
   job137240911631 PASS replaces the older missing-review result.
2. Public lint, unknown team/upstream regression failures, semantic authorization/
   evidence and merged-test-PR replay remain separate. PR15/PR19 remain open and unmerged.
3. C→D adapter proposal/publication and implementation; generation collaborator and
   B→D offline integration; citation/freshness/budget/publication controls; final
   course report/raw sessions/demo packaging. This token fix completes one slice, not D.

## Publication and CI checkpoint

User directly authorized commit/push/new Draft PR in this chat on 2026-11-22 HKT.
Commit: `3d536aa2382f3c4b803dd2b7caf0dd1fe95aed82`. Branch: `codex/d-token-fix`.
PR19 is Draft/open/unmerged and currently mergeable without conflicts.
Run: [45030050665](https://github.com/537Lab/PaperTrace/actions/runs/45030050665).
Schema and AI-use-log pass. Static fails solely public I001; other seven checks pass.
Semantic is BLOCKED `missing-unique-semantic-evaluation-run`; no product model called.
First approval job is BLOCKED `architecture-decision-reference-required`: the
initial PR draft lacked the exact required ADR field although it named ADR001 in
prose. Supervisor added the exact field and read it back; no source/SHA changed.
Attempting to rerun just that job returned HTTP403 because its workflow still runs.
This is a GitHub run-state restriction, not a new permission or approval requirement.
Retry after the active regression completes; independent human source approval
is still outstanding. Raw CI logs are `/private/tmp/d-pr19-<job>.log`.

Tencent D row was updated and read back after publication: status
`ENtsSI2oH6LK3kgBngNnbc`, next `rGmFiy2x8zd4Ho5wfcvaJg`, links
`S0Sbg4WcoUi4ZCF0W1jymC`; correct parent cells verified. C→D block/B note retained.

Group draft (not sent):

> D 的 token 修复已提交 PR19，最新提交 3d536aa，56项D测试通过。麻烦独立审核；PR15和PR19暂不合并。
> https://github.com/537Lab/PaperTrace/pull/19

### Corrected-body live verification (22:02 HKT)

The unchanged `scripts/gates.py --gate test-approval --scope full` was executed
with exact base/head and `--pr-number 19`, using its native read-only live gh
transport (no fabricated review or API snapshot). Exit2 BLOCKED is now
`independent-approve-missing`. The test reference, test approval identity/order,
ancestry, commit times, approved blobs and ADR reference passed far enough to reach
the current-head source-review requirement. This is independent local evidence
against real GitHub, not a claim that the remote old check reran or became PASS.
Raw result: `/private/tmp/d-pr19-live-approval-after-body.json`.
The active regression need not delay asking a human to review source; its result
remains pending and no unrequested background monitor is configured.

Final Tencent readback: status `7xoUn9EdDiVo954vR8PhYW`, next
`B2L2ZHsZ9PsRex1CZOQtdD`, links `S0Sbg4WcoUi4ZCF0W1jymC`; parent cells
verified; C→D historical block and B coordination note preserved.

## Historical 22:30 progress recheck — completed prior CI and remaining D scope

Checked PR19/main/PR15, reviews, local files and Tencent D row again. PR19 remains
Draft/open/unmerged, conflict-free, exact head 3d536aa; its reviews array is empty.
Main remains 6235c33. PR15 remains 3f624b5, open/unmerged, exact tests approved.
Local source is committed and unchanged, only the two known setup edits remain.

Full remote regression has now completed FAIL for that implementation head:

| Suite | Measured outcome |
|---|---|
| Team offline | 411 passed, 1 failed; 412 collected, no collection errors |
| Team runtime | 1 passed |
| Upstream | 324 passed, 82 failed, 7 skipped, 1 xfailed; 9 pending-live |

No prior nodes are missing and inputs_unchanged is true. Run artifacts API reports
zero artifacts. The gate exposes counts and stdout hashes, not a failed-node report;
there is insufficient evidence to identify the lone team failure or classify all
upstream failures as inherited. Do not relabel any unknown failure as D token RED,
public infrastructure or pass. Raw regression JSON/log are under
`/private/tmp/d-pr19-final-regression.*`.

The previously blocked attempt to rerun approval was retried after the workflow
completed. The remote test-approval job 137240270466 completed at
2026-11-22 22:28:07 HKT with BLOCKED `independent-approve-missing`; the old ADR
reference error is superseded. This confirms the corrected body reaches current-head
independent source review in remote CI, rather than only local live verification.
Raw rerun log: `/private/tmp/d-pr19-approval-rerun.log`. Schema/AI-log pass; public
I001 remains the sole static failure; real semantic evidence is still missing.

D scope still outstanding: publish/review the C→D integration test proposal, then
implement the adapter only after exact test approval; generation collaborator and
B→D integration; citation/attempt/budget/freshness/publication controls; authorized
real evaluation and final demonstration/report/raw-session evidence.
The existing C→D test is an untracked local draft on 0fa0d01 and imports D at module
top level. Main does not contain D. Its publication base and collection behavior
therefore need preparation before a tests-only PR; do not directly publish the old
implementation branch as a tests-only proposal. No C→D code/test was changed here.

Immediate priorities: independent PR19 source/safety review + shared CI diagnosis;
parallel preparation of the C→D test publication. A previously sent identical PR19
review request need not be repeated; use a new SHA/feedback or meaningful update.
Tencent current status/next blocks vwOFNFHaTy5RaSGySG9VBu and
dFWjfswK4i6AnJ4IaexFCk were updated/read back under the correct D parent cells;
C→D historical block and B note preserved. No message sent, merge, source edit or
product-model call in this progress check.

## Latest checkpoint — independent approval verified (22:48 HKT)

GitHub API verified two formal APPROVED reviews by ziqilin669 at 22:29:27 and
22:29:57 HKT: [6012760488](https://github.com/537Lab/PaperTrace/pull/19#pullrequestreview-6012760488)
and 6012764069. Both bind exact head `3d536aa2382f3c4b803dd2b7caf0dd1fe95aed82`.
The substantive review reports independent downloaded-snapshot execution with sockets
blocked: all56 D tests, targeted Ruff and mypy pass; six approved blobs unchanged.
It explicitly limits approval to this token repair and excludes generation, C adapter,
publication, concurrency/freshness, real semantic evaluation, full regression or merge readiness.
This supervisor recorded the formal review; no new local tests were run this round.

New run [45033129016](https://github.com/537Lab/PaperTrace/actions/runs/45033129016):
- test-approval job137240911631: completed success, native JSON exit0/PASS.
- schema and ai-use-log: success.
- static job137240911581: FAIL, lint output hash409a1e34 matches previously inspected
  public scripts/paperqa_smoke.py:37 I001; other seven static subchecks PASS.
- semantic job137240911628: BLOCKED missing-unique-semantic-evaluation-run.
- regression: in progress at this snapshot; previous completed failure counts above
  remain historical evidence, not results of this new run.

PR19 remains Draft/open/unmerged at the same head; PR15 open/unmerged at3f624b5.
Only two pre-existing local setup modifications remain. No merge, code/test changes,
commit/push, product-model call or WeChat message. Next development checkpoint is
preparing/publishing the C→D tests-only proposal, then its independent exact-head
approval before adapter implementation; do not repeat the PR19 review request.
Tencent D status VEXmHZ5v7IZcsrmghlurzy, next2IxBQfh7V6IDQtHa3JlPqP and
links tc6pRC14nSdRGRXh35c6Am read back under correct D cells; historical C→D
block and B coordination note preserved. Raw API snapshot:
`/private/tmp/d-pr19-independent-approval-check.json`; native job logs:
`/private/tmp/d-pr19-approved-{137240911631,137240911581,137240911628}.log`.
