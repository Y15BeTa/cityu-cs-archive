# Module D report and demonstration draft

> This file is report and demo source material, not the video script.
> The video narration is the final 13-segment script; on-screen text follows the video content update table.

## Contribution to the report

Module D controls which reviewed evidence may reach the answer model and whether a draft may proceed to release. Before generation, D reads the C review ledger for the selected question and snapshot. An empty accepted set stops before the B Gateway. For an eligible request, the gateway returns the raw answer, the evidence it actually sent, the citation mapping and the answer-model attempt count. D validates these values, checks the review tokens again and preserves unknown citations for diagnosis. D treats the configured provider and model as configuration evidence. The attempt count records observed entries into the answer call, including calls that raise an exception.

The pinned offline replay sent a synthetic text document through the A library, the real C ledger, the B Gateway, and D. The app component from #41 passed the resulting record to the E panel from #35. The replay verified explicit save, reopen, default export without the original evidence text, rejection of an upstream error and preservation of history on duplicate save and navigation. A review reset during the simulated answer call produced `STALE_REVIEW_DURING_GENERATION` with an empty answer body and no citations. A document reimport during the call produced an old-snapshot draft that the D release check blocked with `SNAPSHOT_SCOPE_MISMATCH`. Both scenarios recorded one simulated answer attempt. A separate replay changed A or C after generation and before Save. The prototype rechecked the live identities, cleared the stale pending record and passed the error to E. E disabled Save in both cases and kept the saved history byte stable. An injected input read failure also disabled Save and displayed a generic error. Fresh blocked records continued to support explicit archival.

A follow-up replay combined the D repair in Draft PR #50 (`8f086667`) with the E report components from #35 (`91338a42`). A synthetic B response reported the same evidence ID twice. D rejected the draft with `RESULT_SHAPE_INVALID` and retained validated call accounting. The probe passed the accounting explicitly to E. Save, reopen, and default JSON export preserved `1`, `0`, and `null` as separate values, with the draft marked `failed` and release blocked. This replay exercised the component interfaces. Public page wiring remains a separate acceptance step. [Replay evidence](历史会话/20261124_D50_E35_Rejected_Accounting_Result.json)

An independent B-side replay of PR #50 `8f086667` reported 451 passing B/C/D/E checks, including all six added cases. It distinguished one attempt, zero attempts, an unknown count and missing accounting after E saved, reopened and exported the record. GitHub review `6037341203` approved this exact head, and `test-approval` passed. In a separate local preflight, 24 existing D and B/D boundary tests passed with network sockets disabled, and the request validator accepted six offline candidate envelopes while rejecting four altered envelopes. The fixed-set real-provider evaluation awaits the adopted evaluator, workflow and authorization. [B–D evaluation handoff](61_BD_Semantic_Evaluation_Handoff_EN.md)

## Short demo segment

| Time | Show | Expected display or evidence |
| --- | --- | --- |
| 0:00–0:20 | Open the synthetic document and start with an empty C ledger. Run D. | An abstention and zero answer attempts. |
| 0:20–0:40 | Accept the synthetic evidence and repeat the request. | One answer attempt and `(b1)` mapped to the only sent evidence. |
| 0:40–1:05 | Open the E panel. Click Save, reopen the record and show its default export. | The record keeps its review tokens and `PUBLICATION_COMMIT_UNAVAILABLE`. The default export omits the original evidence excerpt. |
| 1:05–1:30 | Show one mutation during the answer and one before clicking Save. | C reset during the call clears the answer. A reimport before Save makes the prototype disable archival of the old draft. The earlier history remains intact. |

Label the demonstration as an offline component replay using a synthetic corpus, a fake answer model and an injected interface driver. Use the new run results if the component revisions change. The comparison here is a controlled input change from an empty ledger to one accepted item, a traceable answer and then a revoked answer. Use the two-revision comparison below for the same-input part of the demo. Real-provider quality evaluation is also pending.

## 45-second recording option

Record the component replay on the version the team selects for the demo. Identify the segment as a synthetic offline replay on screen. The [replay script](历史会话/20261123_D_Public_Panel_Replay.py) and [saved results](历史会话/20261123_D_Public_Panel_Replay_Result.json) give the rehearsal reference.

| Time | Show |
|---|---|
| 0:00–0:10 | Empty review and abstention. |
| 0:10–0:22 | One accepted excerpt, the linked citation, and one simulated answer attempt. |
| 0:22–0:34 | The saved record after reopening. Point to the blocked publication status and the export without the excerpt. |
| 0:34–0:45 | A review reset blocks the old draft. |

> We used a synthetic document and a simulated answer model. With an empty review, D stops before the answer call. After I accept one excerpt, D records one simulated attempt and ties the citation to the excerpt. I can save and reopen the record in E. Publication stays blocked, and the default export hides the excerpt. After I reset the review, D blocks the old draft.

## Same-input comparison for the team demo

Show the same synthetic B response on two pinned D revisions. It reports one evidence ID twice and valid diagnostics for one simulated answer attempt. Put the results side by side and label the runs “Synthetic offline regression”.

| Revision | Draft result | Observed attempt count returned by D |
| --- | --- | --- |
| Before the repair, #43 `c36ad0bf` | Rejected with `RESULT_SHAPE_INVALID` | The diagnostic record is lost |
| With the repair, #50 `8f086667` | Rejected with `RESULT_SHAPE_INVALID` | `1` |

> Both versions reject the same malformed response. Before the repair, D also drops the diagnostic record, including the model attempt we observed. After the repair, D still rejects the draft and reports that one attempt. The repair makes the failure traceable while preserving the evidence check.

Use the archived logs as the on-screen source. The six added cases on #43 yielded three expected failures for lost valid accounting and three passing controls for missing or invalid accounting. On #50 all six passed. Use #49 `476fbae9` to show where the regression tests received independent approval and #50 to show the separate implementation review. [Before evidence](历史会话/20261124_PR43_Malformed_Accounting_Verification.json) · [After evidence](历史会话/20261124_D_Duplicate_Sent_Fix_Verification.json) · [OpenCode implementation record](历史会话/20261124_OpenCode_D_Duplicate_Sent_Fix_Submission_EN.md)

## Optional 20-second follow-up for Q&A

Open the saved replay output and show the three entries under `cases`. Point to `attempts_saved_and_exported`, then to `draft_status` and `release_reason`. [Replay evidence](历史会话/20261124_D50_E35_Rejected_Accounting_Result.json)

> When the gateway reports the same evidence twice, D rejects the draft.
> It still keeps the validated call accounting. In our offline replay,
> E preserved one attempt, zero attempts, and an unknown count through
> save, reopen, and export. Release stayed blocked in all three cases.

## Verification and governance evidence

### Delivery evidence checked on 24 November 2026, 22:12 HKT

The report editor can use the following claim-to-evidence map. The current D checkout is clean at #50 `8f0866675157b3e8fdce264ba3cd6e65e8e3892f`. GitHub still shows #32 and #50 as approved, open drafts; static analysis, regression and semantic evaluation have failing checks. The evidence audit checked stored results and committed bytes offline. It did not rerun product tests or generate new answers. [Audit and GitHub readback](历史会话/20261124_D_Resume_Evidence.json)

| Report claim | Evidence to show | Scope to state |
|---|---|---|
| `FR-D-01`: no accepted evidence stops before generation | `test_answer_generation.py::test_gn_d01_no_approved_evidence_abstains_before_generation`; [stored preflight](历史会话/20261124_BD_Semantic_Request_Preflight_Result.json) | Existing offline tests with simulated collaborators. |
| `FR-D-02`: unknown citations and stale identities block the answer or release | The DET case mapping in [61](61_BD_Semantic_Evaluation_Handoff_EN.md#d-side-safety-checks-24-november-2026-hkt) | Fixed evaluator outputs remain a separate deliverable. |
| Rejected duplicate `sent` evidence retains valid diagnostic accounting | [D50/E35 replay](历史会话/20261124_D50_E35_Rejected_Accounting_Result.json), cases `observed`, `zero`, `unknown` | Real D/C/E components, synthetic B response, explicit metadata mapping; preserves `1`, `0`, `null`. |
| The observed B/D request format still needs alignment | [Actual model-boundary capture](历史会话/20261124_BD_Actual_Message_Offline_Result.json) | One simulated answer entry; the prose user template fails Gate 4. The constructed JSON control is a separate comparison. |
| Generation-time review revocation and source change are detected | [Freshness replay](历史会话/20261124_D_Stale_Handoff_Probe_Result.json) | This older combined replay pins D #43, app #41 and E #35; it is not a newly run #50 integration. |
| Development used independently approved tests and a recorded OpenCode implementation | #49 `476fbae9` approval before #50, #50 exact-head review, and the [implementation record](历史会话/20261124_OpenCode_D_Duplicate_Sent_Fix_Submission_EN.md) | Current report preparation used Codex; it is not a new OpenCode development session or a human approval. |

For the 45-second segment, show the empty-review stop, traceable mock draft, blocked archived record and reset rejection. Keep the on-screen label “Synthetic offline component replay”. Use the pinned same-input comparison above. The team still needs to select the recording commit for the combined demo. The versioned B serializer, final publication transaction, real-provider scores and complete green CI are pending.

- The #43 candidate is `c36ad0bffb5b7e7d0465e0b7309e14d2098c400d`. Test approval #42 covered `aa9283d1928299d0c50ae55272477cc52c593834`, the direct parent of the implementation. The test tree and the approved plan match. Review the implementation at its actual head.
- The complete 585-case team offline inventory passed on the same clean candidate in two runs. The initialization interpreter ran 582 tests, including the native OpenCode checks. The locked runtime ran the three PaperQA2 bridge cases and the runtime smoke. The separate full runner still failed. The preserved upstream sample recorded 126 passes and 48 failure events before its 210-second diagnostic timeout. Three sampled `SocketBlockedError` cases reproduced on both the base and #43. The remote job reported failure and did not expose its failing nodes.
- The 9,000-token trigger reaches the B adapter. A controlled probe observed unchanged evidence at 9,000 and 9,001 tokens and a pre-call refusal at 12,001. Compression, the accepted prompt constraints and the smaller-window policy remain open work.
- The final release result requires a commit that compares current A and C identities while the write is protected. Formal publication, runtime public-page orchestration, and real semantic evaluation are outside the results above.

Internal evidence for the report editor is in the [acceptance record](59_D_Integration_Acceptance_EN.md), the [pinned replay](历史会话/20261123_D_Public_Panel_Replay_Result.json), the [generation-time freshness probe](历史会话/20261124_D_Stale_Handoff_Probe_Result.json), the [save handoff probe](历史会话/20261124_D_Save_Handoff_Probe_Result.json), the [full regression evidence](历史会话/20261124_PR43_Local_Full_Regression_Diagnostics.json), and the [remote check readback](历史会话/20261124_PR43_Remote_Checks.json). The supervised OpenCode implementation prompt is retained with the [session export](历史会话/20261123_OpenCode_D_Accounting_Implementation_Session.json). The freshness probe, GitHub checks and evidence drafting were performed by Codex in the follow-up session. Member identities, contribution proportions and personal reflections belong to the team’s final report. Personal reflection draft: [62_D_Reflection_EN.md](62_D_Reflection_EN.md). Report section draft: [63_D_Report_Section_EN.md](63_D_Report_Section_EN.md).
