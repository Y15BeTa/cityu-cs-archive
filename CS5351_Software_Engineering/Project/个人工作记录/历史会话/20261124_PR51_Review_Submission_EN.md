# PaperTrace PR #51: independent tests-only review

Checked: 2026-11-24 19:09 HKT. Latest reviewed HEAD: `c3e40aaa12dbc2ab7b5398ca3a989758a4fb641a`; current disposition APPROVED. Initial reviewed HEAD was `df42a5c8d2c60c30414e5cfbe361c265639b73fb`. Review started at `80fc2d7`; the author corrected only the AI-use timestamp during review. That fix was incorporated, and the test bytes are unchanged between the two commits. This review makes no real model calls and does not authorize dispatch or protected implementation.

## Final disposition (2026-11-24 19:13 HKT)

[APPROVED review 6038165664](https://github.com/537Lab/PaperTrace/pull/51#pullrequestreview-6038165664) supersedes the initial Request Changes. GitHub readback confirms exact HEAD `c3e40aaa12dbc2ab7b5398ca3a989758a4fb641a`, OPEN and unmerged. Both initial findings were addressed: targeted Ruff passes and eleven omitted-ID adversarial controls were added with a positive baseline plus exact downstream rejection reasons. No previous tests, protected implementation, schema, dataset, thresholds or workflow changed.

Independent execution of both semantic files: **43 PASS / 13 expected RED (56 total)**. Existing semantic nodes account for 39 passes; the original four transport negatives also pass. The omitted-ID positive and eleven negative-baseline guards hit the old schema; evaluator preparation stops at missing evaluator. A scratch-only in-memory compatibility shim enabled all **16 transport/invariant controls** to reach and pass their intended assertions. The revised quality control detects the earlier score-bypass mutant. This is test-contract verification, not a deployed implementation or real model result.

Next: implement only the approved slice after this exact approval, preserve test/plan blobs, and reference `Test approval PR: #51`. Protected verifier/schema/workflow changes still require their planned independent safety review/ADR/adoption. Dispatch/preflight/authenticated-rating intake and real product B/D integration require their planned tests/authorizations. No provider call or budget was authorized here.

Copyable team message: #51 最新 c3e40aaa 已 Approve，补测和 Ruff 问题已解决。保持开放，可按获批测试继续推进本切片实现；真实调用另行授权。

## Initial review (superseded)

[Review 6038110131](https://github.com/537Lab/PaperTrace/pull/51#pullrequestreview-6038110131) is CHANGES_REQUESTED on the exact reviewed commit. GitHub readback confirms the PR remains OPEN and unmerged. Two inline comments were submitted on the new test file. [Actual local output and API receipts](20261124_PR51_Review_Evidence.json) are retained privately.

## Initial findings (resolved in c3e40aaa)

The artifact upload ordering blocker is valid: the current trusted schema requires an artifact ID inside an immutable report before the server assigns that ID. The proposed server binding approach preserves the intended controls in the plan. No source, schema, workflow, dataset, or old tests change in this proposal.

Independent pytest execution of both semantic files produced **43 passed / 2 expected RED**: the new omitted-ID positive control hits the existing report schema, and request preparation stops at missing evaluator. The six new nodes alone produce 4 passed / 2 expected RED. These expected failures do not block approval. Targeted configured Ruff independently fails **I001** in the new file's import block, separate from the old shared lint issue. The first AI-use timestamp issue was fixed by `df42a5c8` and is not an outstanding finding.

1. **P2: Add original invariant rejection tests for the new omitted-ID report format.** Current new coverage checks a valid omitted-ID report, legacy wrong/null IDs, and server run/digest mismatch. Existing original adversarial cases retain artifact_id. A scratch-only diagnostic mutant normalized omitted IDs and intentionally skipped scoring validation for that format: all five new transport nodes passed, yet a correctly rehashed and server-bound report with citation precision **0.9523809523809523** was accepted despite the fixed threshold **1.0**. This demonstrates missing test coverage; it is not a claim that the unmodified verifier already accepts that report. Add omitted-ID quality/rating, request-substitution, independent authorization/post-review, runtime and budget negatives that fail at the intended downstream checks after schema support exists. Keep legacy controls and old tests unchanged. The mutation probe is deliberately unsafe diagnostic code, not a candidate implementation.
2. **P2: Fix the new file's configured Ruff import ordering.** Rerun `python -m ruff check --config papertrace.ruff.toml test/offline/test_semantic_execution_proposal.py` and report the result honestly.

The broad workflow/dispatch/rating-intake plan still requires its proposed preflight, budget and secret tests plus independent protected implementation review before adoption. This small proposal must not be interpreted as authorization to call a provider. B/D actual request serialization and offline wiring may continue within their separately approved scopes.

Next minimum action: the author adds focused omitted-ID adversarial controls and fixes import ordering, updates actual verification/disclosure, and requests a review of the new exact commit. Keep #51 open and unmerged. The reviewer did not edit the author's source, tests, plan, workflow, schema, thresholds, or configuration.

## Exact submitted review

Request changes on exact HEAD `df42a5c8d2c60c30414e5cfbe361c265639b73fb` (review began at 80fc2d7; the subsequent timestamp-only fix has been incorporated).

The immutable artifact-ID ordering problem is real: the current schema requires the pre-upload report to contain a server-assigned ID, and _verify also compares it afterward. The server-bound replacement direction is appropriate. The scope remains tests/plan/disclosure only, with no verifier/schema/workflow/dataset changes and no model calls. Independent execution of the existing semantic suite plus this proposal gives 43 passed / 2 expected RED: report-schema-violation for the omitted-ID positive control, and IMPLEMENTATION_MISSING for evaluator. Those two expected failures are not blockers. The updated AI-use timestamp issue is fixed in this HEAD.

Two changes are needed before approving the new test contract:

1. [P2] Exercise the original quality/security invariants on the NEW omitted-artifact-ID format. Currently only the positive control and two server run/digest negatives use omission; the existing legacy adversarial suite retains artifact_id. A scratch-only deliberately weakened verifier that normalizes the omitted ID but skips scoring validation on that format passed all five new transport nodes, while accepting a rehashed, correctly server-bound report with citation_precision=0.9523809523809523 (required 1.0). This is a coverage finding, not a claim that the current verifier already accepts that report. Add omitted-ID negative controls for invalid ratings/quality thresholds, unauthorized or substituted request material, missing/invalid independent authorization or post-run report adoption, and relevant runtime/budget bindings. Ensure each control fails for the intended invariant after the valid omitted-ID control reaches the common validation path; an early schema rejection alone must not count as that protection. Retain the existing legacy controls and original tests unchanged. The trusted workflow and dispatch/intake design still needs its planned dedicated preflight/budget/secret tests and separate protected implementation review; this test proposal must not be treated as blanket authorization to dispatch models.

2. [P2] The newly added test/offline/test_semantic_execution_proposal.py itself fails configured Ruff I001 at lines 3-9. This is additional to the known shared baseline issue. Fix import ordering in this new file and rerun its configured Ruff check.

Please update the proposal/verification metadata honestly, then request review of the new exact SHA. Keep PR #51 OPEN and UNMERGED and do not begin protected verifier/evaluator/workflow implementation on this unapproved test revision. No thresholds or safety requirements should be relaxed. Codex performed this AI-assisted independent review in response to Y15BeTa's classmate-PR review request; no author source, tests, schema, workflow or configuration was edited. The temporary mutation probe is diagnostic only and is not an implementation candidate or real evaluation evidence.


## Copyable group reply

#51 已复审，暂 Request Changes：请补「省略 artifact ID」新格式下的阈值/授权等负测，并修复新增测试文件的 Ruff 排序。现有 2 个预期 RED 没问题；补齐后发新 HEAD，我再复审。

## Exact final submitted review

Approve the revised tests/plan contract at exact HEAD `c3e40aaa12dbc2ab7b5398ca3a989758a4fb641a`, superseding my Request Changes on df42a5c8.

Both findings are resolved. The new file passes configured Ruff. Eleven added omitted-ID adversarial controls cover quality thresholds, rating rationale, substituted/unauthorized request material, missing/wrong-head authorization, report-adoption hash, installed runtime, attempts, cost and timeout. Each first requires a valid omitted-ID report to PASS, then requires the specific downstream rejection reason, so early schema rejection cannot masquerade as invariant protection. The original six nodes and the existing semantic suite are preserved. Plan and disclosure accurately record the revision and retain separate protected workflow/preflight/intake review.

Independent execution of both semantic files gives 43 passed / 13 expected RED (56 total): 39 existing semantic nodes pass, four original transport negatives pass, while the omitted-ID positive and eleven new baseline guards stop at the old schema, and the evaluator preparation case stops at IMPLEMENTATION_MISSING. These results do not claim a working new verifier/evaluator. Targeted Ruff passes.

To check that the new assertions reach their intended failure points, I used a scratch-only in-memory diagnostic shim supplying the server ID to the parsed report while retaining all existing downstream checks: all 16 transport/invariant controls passed, including the eleven exact rejection reasons. The revised quality test also detects the previously demonstrated score-bypass mutant. This shim was not written into repository source or used as implementation/evaluation evidence; no author tests, verifier, schema, workflow, dataset, prompt or threshold was edited.

Approval is for this test/plan slice, not permission to call a provider, spend budget, adopt protected gate changes, or claim real semantic quality. The subsequent implementation must start after this exact approval, retain the approved test/plan blobs, reference `Test approval PR: #51`, and obtain the planned ADR/independent protected implementation review before adoption. Evaluator/workflow/serializer compatibility, dispatch authorization, bounded budget, authenticated human-rating intake, and real B/D integration still need their explicitly planned tests and approvals. No direct provider side channel may be presented as product integration. Keep PR #51 OPEN and UNMERGED.

Codex submitted this AI-assisted independent review for Y15BeTa under the account holder's classmate-PR review request. No actual model calls were made.
