# PR #43 malformed accounting handoff

November 24, 2026 HKT. This record accompanies the proposed six-case regression.

Actual prompt sent to Codex in this conversation

> 那么接下来有什么需要补的，请你列举代办清单，然后开始做。

The previous exchange fixed the target at PR #43 and identified the
independently reported duplicate `sent` accounting loss and the INV-07
scope question. Codex checked the remote head and review list, wrote the
local test and English design drafts, and ran the verification in the
[execution record](20261124_PR43_Malformed_Accounting_Verification.json).
The current candidate has no supplemental implementation commit. This is
an edited session record with the verbatim request and captured command
results. The chat has no exported raw transcript or confirmed model ID in
this record. Model attribution for the draft is Codex.

## OpenCode test preparation prompt ready for supervisor use

Status is prepared. No OpenCode request or receipt exists for this prompt.

> Use the supervised `papertrace-build-D` role for test preparation only.
> Read the PaperTrace project instructions and the scoped D requirements.
> Verify the intended local validation baseline is
> `c36ad0bffb5b7e7d0465e0b7309e14d2098c400d` and the earlier accounting
> tests and plan match approved #42
> `aa9283d1928299d0c50ae55272477cc52c593834`.
> The first two items are the only proposed writable paths.
>
> - `test/offline/test_d_malformed_generation_accounting.py`
> - `docs/team/designs/module-D/20261124-d-malformed-generation-accounting-tests.md`
>
> Verify the supplemental test and plan against the #43 pre-review. Use a
> synthetic gateway with B's actual public result type and a duplicate
> `sent` ID. Assert `RESULT_SHAPE_INVALID`, empty result/body/sent/citations,
> unchanged validated review tokens and one gateway invocation. Make valid
> reported accounting readable on the proposed internal outcome separately
> from the rejected result. Preserve a positive count, explicit zero, and
> unknown count. Ensure absent accounting, a boolean count, and a blank
> provider produce no diagnostic accounting. Keep product imports out of
> collection and preserve the prior approved test and plan.
>
> Run the new file with the existing offline pytest configuration and
> targeted Ruff. Run the related accounting and generation tests using the
> same interpreter, reporting any explicitly deselected L2b cases. Report
> observed exits, requirement coverage, file identities, exact prompt and
> actual session evidence. The expected local baseline is six collected,
> three behavior failures at accounting retention and three controls passing.
> Product source, CI and permissions are outside the writable scope. Use
> synthetic inputs, zero product-model calls and the existing environment.
> Stop at the tested draft and preserve the real session for disclosure.

## Local test proposal package

Codex continued after the student reported posting the group update. The
verbatim request was “我把消息发在群里了，目前还没有回复。现在此刻我有什么可以独立继续完成推进的吗？”

The candidate patch was built from approved #42 `aa9283d1` against the
then-current `main` target `6235c33d`. It adds exactly the supplemental test
and English design. Applying it to an independent temporary Git index with
`git apply --cached --whitespace=error` reproduced tree
`13ecd03bb8a78599a9df233aba2c60bafb31956d`. All 17 cumulative changed paths
relative to that target satisfied the trusted main validator's test proposal
path rules. The full offline collection on the archived tree collected 591
cases, including the six supplemental cases. Targeted Ruff passed. The
candidate remains local and the shared AI-use disclosure is pending for
publication. The [patch](20261124_PR43_Malformed_Accounting_Test_Candidate.patch)
SHA-256 is `1a97fac82809ca7b87c3a95cea3696b2953ad51233ee688bca0a1d505aafbdf7`.

Proposed test PR description

> This test proposal extends the approved D accounting test tree from #42.
> Six cases pin the boundary for rejected B results. A duplicate sent ID
> still produces `RESULT_SHAPE_INVALID` with an empty draft body and no
> sent or cited IDs. Valid accounting remains readable for internal
> diagnostics. On #43 `c36ad0bf`, three accounting retention cases fail at
> the expected assertion and three controls pass. The cumulative test
> proposal collects 591 offline cases. Targeted Ruff passes. Please review
> and approve the test proposal's exact head. The proposal will stay open
> for the implementation workflow.

The trusted main verifier compares the implementation PR's creation time
with the proposed test approval and applies the same ordering to the
implementation commits. The existing #43 PR was created on November 23,
2026 at 16:13:04 UTC. A supplemental approval acquired now requires a later
implementation PR if the team chooses this cumulative approval route. The
alternate route is an incremental follow-up after the existing implementation
lands and the team establishes the new baseline. Confirm which path the
reviewer wants before changing the existing PR reference. The pending
INV-07 scope question remains separate from this local packaging step.

## Subsequent checkpoints

1. Prepare the approved-channel test proposal and verify its base, file
   scope and disclosure. Request a formal independent review on the new
   test SHA. The current #43 draft remains the implementation reference.
2. Ask the #43 reviewer whether outbound authorization, budget, attempt
   limits and deadline can remain a separately tracked INV-07 slice. The
   English test design includes copy-ready PR scope wording.
3. After the independent test review, apply the D-local fix. Run the new
   and existing tests and confirm the locked B-to-D bridge. Send the
   resulting implementation SHA for source review.


## Publication and review handoff

On November 24, 2026 HKT the student relayed the reviewer's agreement to
schedule INV-07 outbound authorization, budget limits and the deadline
separately. The relevant request reproduced in the student's message was:

> D 的 PR #43：同意把模型出站许可、预算和时限（INV-07）单列后续任务，不卡 #43，在 #43 把当前账目和离线接线范围写清楚就行。那 6 项重复 sent 补测 PR 提上来后发我一下，我第一时间看。

Codex applied the archived patch to a separate worktree based on the exact
approved #42 commit, recorded the agreement in the design, and appended
`D-MALFORMED-GENERATION-ACCOUNTING-TESTS-20261124-01` to the AI-use log. The
incremental commit contains exactly the test, design and disclosure. The
full offline collection completed with 591 cases and targeted Ruff passed.
Schema and AI-use log passed on the exact committed head against `6235c33d`.
GitHub Actions run `45322118002` showed passing schema, AI-use log and
semantic-evaluation checks, failed test-approval and static-analysis
checks, and regression in progress. The failed job logs were unavailable
while the run remained active.

The GitHub readback confirmed the following:

- Test proposal #49, base `main`, head
  `476fbae91d6d56988bdfd89c5c3004c49b05f44a`, open and ready for review.
  The 17 cumulative paths contain test, fixture and documentation files.
- PR #43 at `c36ad0bffb5b7e7d0465e0b7309e14d2098c400d` remains an open draft.
  Its body records the INV-07 separation and links #49. Its existing #42
  approval reference continues to apply.

This entry is an edited Codex session record. The exact test preparation
prompt remains above with its undispatched status. The verification JSON
records the prior behavior run. The publication run collected tests and
checked packaging, with no additional product-model or live tests.

## Draft OpenCode prompt for the implementation after independent approval

Draft only. Record the effective GitHub review and exact test head before
starting the supervised `papertrace-build-D` implementation session. The
implementation PR must be created after that approval.

> Use the approved PR #49 head
> `476fbae91d6d56988bdfd89c5c3004c49b05f44a` as the test ancestor after the
> supervisor verifies its independent GitHub approval. Read the project
> rules and the #49 design. Use PR #43 `c36ad0bf` as the existing D source
> reference and preserve the traceable B and D dependency commits recorded
> there. Restrict new business changes to D `generation.py` and
> `b_gateway_adapter.py`.
>
> Fix the loss of diagnostic accounting when B returns duplicate sent
> evidence IDs. Reject the result with `RESULT_SHAPE_INVALID`, retain the
> validated review tokens and keep the draft body, sent IDs and citations
> empty. Expose independently validated B provider, model and the observed
> count on the internal outcome. Preserve 1, explicit 0 and unknown None.
> Leave accounting absent for the three invalid or missing controls. Keep
> the single gateway call and the existing failure/release behavior. The
> scope excludes INV-07 authorization, budget and deadline controls.
>
> Preserve every approved test, fixture and plan blob. Run all six new
> cases, the existing D accounting and generation suites, and offline
> bridge verification with the locked runtime and fake models. Record
> the commands, statuses and any exclusions. Use the existing runtime.
> Save the prompt and actual session receipt. Stop at verified local
> changes for supervisor packaging. The follow-up PR must reference #49.
