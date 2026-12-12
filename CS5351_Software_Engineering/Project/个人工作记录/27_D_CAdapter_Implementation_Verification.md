# D C→D adapter — supervisor verification and frozen publication candidate

Updated: 2026-11-23 06:31 HKT. Publication is complete at exact head ab2df44c575536f9ef5991bc0dfb6bf42b34168c, tree76666f9b937875b896e8a3f35d0068057719a56f. Exact-head independent review 6014854354 is APPROVED and test-approval now passes; shared CI resolution is pending. Older sections below are historical snapshots; the current follow-up is in 28_Shared_CI_Diagnostics_Preparation.md. No PR was merged; no product-model call occurred. The following measurements and frozen-candidate sections retain their pre-publication evidence.

## Source and authority

- Authoring tree: /Users/user/Documents/CS5351/Project/PaperTrace-D-c-adapter, branch codex/d-c-adapter, HEAD f26e4fc2768de44da556b204295c2dfa2b94f10c.
- New adapter is21 lines, SHA25672e5babd5543f4f496f1cd1bbd7b7479b32affb31d1ee3701e24c9c568829915. Original author record is192 lines, SHA256302b5eb1c9f4e957932e6627035493a4696f17988c78fd64ef215f876b135678.
- The adapter only stores C's public ReviewLedger and returns projection(question_id) directly. No cache, token reconstruction, ledger writes, exception wrapper or model calls exist in that source. Approved integration tests verify real C ledger and sequential reset behavior, scope rejection and exact fault propagation.
- 338 protected tracked files, six restored D19 source/ADR dependencies, two final setup hashes and the real empty index match preparation evidence. The five historical source files, ADR and historical token implementation record are copied unchanged into the candidate; Codex did not author business source or tests.
- Fresh GitHub API: main6235c33; PR19 exact3d536aa Draft/open/unmerged with reviews6012760488/6012764069; PR20 exactf26e4fc open/unmerged with APPROVED Review6013460068 by537Lab. No new implementation approval exists.
- Candidate excludes both local setup files, preserves eight approved test/fixture/plan blobs and appends disclosures. All19 existing PR20 log entries plus five missing PR19 entries retain identical parsed values; two truthful current entries make26 unique IDs. Original author record remains untouched; only its candidate copy receives supervisor addenda.

## Independent measurements

| Check | Result |
| --- | --- |
| C→D integration / old D / C | 15 /56 /24 passed |
| Restricted authoring full offline | 427 collected;5 failed/420 passed/2 skipped |
| Paired baseline excluding integration | 412 collected;5 failed/405 passed/2 skipped |
| Clean candidate full offline | 427 collected;1 failed/424 passed/2 skipped |
| Target Ruff / mypy / static preflight | PASS /PASS11 files /PASS |
| Candidate schema / AI-log / whitespace | PASS /PASS /PASS |
| Full candidate static | Only public paperqa_smoke.py:37 I001 fails; other7 subchecks pass |

Exact JUnit comparison before→after: only13 integration availability failures become passes; all other427 node identities and states remain unchanged. Full-minus-paired is exactly15 passing integration items, and all412 prior node states agree. Restricted→clean: exactly four test_opencode_configuration permission-contract failures become passes. The remaining ps PermissionError is environment-dependent: author reports it passing; supervisor observes it failing. Neither observation is overwritten or described as a product repair. Two skipped executable OpenCode checks are not passes.

Full upstream/live/product-model/real semantic evaluation, native-engine E2E, remote CI for the new implementation and independent human source review remain NOT_RUN/pending. Local schema remote_enforcement is NOT_DEPLOYED_OR_VERIFIED.

## Frozen candidate

- Patch: [27_D_CAdapter_Implementation_Candidate.patch](27_D_CAdapter_Implementation_Candidate.patch)
- Patch SHA256: 8cbc377c6b035c51fc268e07f9f7e828bc1501d85ef3afd5db25b1cfc69cab45
- Exact tree: 76666f9b937875b896e8a3f35d0068057719a56f
- Ten changed paths relative to approved test head; cumulative diff to main contains18 paths because it retains approved tests/plans.
- Forward apply check, apply to a separate temporary index, exact reconstructed tree and reverse check all pass. Authoring index/branch and all source/tests/setup remain unchanged.
- Private PR body: [27_D_CAdapter_PR_Body.md](27_D_CAdapter_PR_Body.md).
- Proposed title: feat(D): read C review projections through the answer port.
- Later publication must start from the recorded approved head, stage only these ten candidate paths and check exact tree before normal push/new Draft PR. Do not amend/push PR19 or merge/close PR15/19/20. Refresh remote state before publication.

| Path | Candidate Git blob |
| --- | --- |
| src/papertrace/answer/__init__.py | 55e6db94ed3327d3472af387c5f85055026fcbc0 |
| src/papertrace/answer/eligibility.py | 11e62e9aee9614f15293b17cc5006cb6f017e012 |
| src/papertrace/answer/errors.py | 456a807399eb7ac1f89a1548915b0b6e1470f63e |
| src/papertrace/answer/model.py | 87fa9c906d84661f94e353ce433afbe3aeb2b577 |
| src/papertrace/answer/service.py | e83a054ecdff73824784b66d67e5f12048409baa |
| src/papertrace/answer/c_adapter.py | ad7e55d6d2e33c786ba89d1ab9151b0e15ad74a9 |
| docs/architecture/adr/001-architecture.md | 96706609695b926382ba647ad6096b2978940812 |
| docs/team/designs/module-D/20261123-d-c-adapter-implementation.md | 349abe4457ce1b9b39ac037d53c06a8d9182e648 |
| docs/team/designs/module-D/20261122-d-validated-token-implementation.md | bff5adfd806b072b38e76e01782156e9162e4059 |
| docs/ai-use-log.yaml | 3e8fbaab3c7a57ed0042cc973e0407bddc81a38f |

## Evidence and next action

- Restricted results: /private/tmp/d-c-adapter-after/results.json, per-command log/XML.
- Candidate results: /private/tmp/d-c-adapter-after/candidate-results.json.
- Frozen manifest: /private/tmp/d-c-adapter-after/publication-manifest.json.
- Disposable clean candidate: /var/folders/7f/_wqjqwg50zq6lgh5s73l2ghh0000gn/T/d-c-adapter-publication-o4w2h02p. Its temporary index holds the frozen candidate; no new commit exists. The original checkout index is empty.
- If temporary evidence is lost, reconstruct from the frozen patch and exact approved base, then reverify rather than treating old results as new measurements.
- Publication is complete under direct user authorization. Next: independent source/safety review of exact PR21 head; resolve current CI blockers. Generation waits for B citation/sent decisions; no repeated Plan/Build step is required.

Tencent own D status/next were updated and read back exactly: LtKQUBspbZBZLbT4zqvXFK / s4gINNwiXW7pwFKPtGhHc8, with the original parent cells and historical B coordination tail/C→D block preserved. Local progress is synchronized. No WeChat message was sent.


## Publication — 2026-11-23 HKT

- Commit: ab2df44c575536f9ef5991bc0dfb6bf42b34168c, parent f26e4fc2768de44da556b204295c2dfa2b94f10c; created06:01:55HKT, after exact test approval.
- Normal push: origin/codex/d-c-adapter. New Draft PR21: https://github.com/537Lab/PaperTrace/pull/21, created06:02:29HKT. Attached to current chat.
- Remote readback: exact SHA/base,18 cumulative paths, Draft/open, required test/ADR body lines; eight approved blobs and PR20 ancestry PASS. PR15/19/20 remain open/unmerged.
- Exact commit tree matches frozen candidate. Source/setup identities preserved; index empty, only the two local setup files remain modified and excluded.
- Run45075430367: schema/ai-log PASS; test-approval BLOCKED independent-approve-missing; static lint FAIL with other7 subchecks PASS; semantic BLOCKED missing-unique-semantic-evaluation-run. Regression was IN_PROGRESS at this initial snapshot; final results follow below. Local public I001 finding is independently known; remote lint exposes hashes, not node diagnostics.
- Evidence: /private/tmp/d-c-adapter-after/pr21-publication.json, pr21-jobs.json, pr21-gates.json and per-job logs. No new test/source writing or real evaluation was performed for publication.

- Tencent own D row updated and read back exactly: statusOW2CtqgCJ6PdOimUtNASwW underFiewqfvWaCsgYE7oFps6kQ; next rT4ey0l7XlvxP6EZ1jxT3s underQtEvdYDTYT79JopmY9YLlm. Historical B tail and C block preserved. No WeChat message sent.

## Additional read-only publication checks

- Remote lint is independently bound to the measured local candidate: both have1263 output bytes, stdout SHA256409a1e341be8fedccc9ace82ff031fd68d5879ec169d344ef94033624f2bc7ca and empty stderr hash. The local Ruff diagnostic is only unchanged scripts/paperqa_smoke.py:37 I001. This supports attributing this remote lint failure to that shared defect; other7 remote static checks pass.
- Conditional post-merge risk remains in the adopted gate (gate_evidence.py:445): if the referenced test PR becomes merged at the later implementation merge time, the implementation PR creation time cannot be after that future test merge. The current branch checks implementation_created <= max(approved_at, test_merged_at). This is source analysis, not an actual post-merge replay, and no merge was performed. Gate owner must resolve/verify this behavior before eventual merge; do not merge the RED test proposal or rewrite history to work around it.

## Final remote results and handoff

Run45075430367 completed. Schema and AI-use-log PASS. Test approval remains BLOCKED independent-approve-missing; static FAIL only shared I001 (seven other checks PASS); semantic BLOCKED missing-unique-semantic-evaluation-run.

| Remote suite | Actual outcomes |
| --- | --- |
| team-offline | 427 collected;426 passed/1 failed; no skips |
| team-runtime | 1 passed |
| upstream | 324 passed/82 failed/7 skipped/1 xfailed;9 pending-live |

No collection/configuration errors, no missing prior nodes, inputs_unchanged=true. The upstream inventory lists377 collected IDs while reported outcomes sum to414; this field-count discrepancy remains unexplained, so both native fields are retained without a reconstructed combined total. Remote failure assertions/node outcomes are not exposed in the summary; the artifacts API returns0 artifacts. The single team failure cannot be attributed to local ps failure from totals. Likewise82 upstream failures cannot all be declared inherited/expected without diagnosis.

PR21 body now includes actual CI outcomes. Tencent status yIpL9hb93g0RHvOYC0vw0b and next rT4ey0l7XlvxP6EZ1jxT3s were read back exactly under original D parents; C historical block and B history tail preserved. Local progress synchronized. All PRs remain unmerged; no source/test scope expansion, install, product-model or WeChat send occurred.

Next: independent human source/safety review of exact ab2df44c575536f9ef5991bc0dfb6bf42b34168c; shared diagnostic/lint/semantic work and conditional merge-replay resolution. Generation test publication waits for B interface confirmation; no generation implementation is authorized by this adapter publication.

Short WeChat draft (not sent):
D 的 C→D 只读适配器已提交 PR #21（Draft），麻烦未参与本次开发的同学对精确提交 ab2df44c575536f9ef5991bc0dfb6bf42b34168c 做源码/安全审核并 Approve。15项C→D与旧D56项本地测试通过，其余CI问题仍待处理，暂不合并。https://github.com/537Lab/PaperTrace/pull/21

## Approval and diagnostics follow-up — 2026-11-23 06:31 HKT

Review6014854354 by537Lab independently APPROVED exact ab2df44c at06:26:32HKT. Test-approval is SUCCESS in the refreshed checks. The earlier missing-review statements and WeChat draft above are historical and superseded; do not send another approval request for this unchanged head. PR21 remains Draft/open/unmerged.

The new review-triggered run45077741441 regression is IN_PROGRESS; run45075430367 was also rerun, so captured earlier counts are specifically bound to original job137371485693. Source inspection resolves the counter type, not the actual failure cause: outcomes are pytest report-event counters, and cannot be read as a distinct-node count. No failed-node traceback is available. See28_Shared_CI_Diagnostics_Preparation.md and its chat-only Plan prompt for the next step. No shared code/test/CI change is made by this follow-up.
