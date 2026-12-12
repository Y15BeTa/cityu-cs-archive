# Module D annotated sessions: planning and the PR #50 repair

Draft for the student's factual review, 25 November 2026 HKT. Two raw archives are indexed here. The annotations mark where the supervising student approved, narrowed, or rejected the agent's work, and why. Quotations are from the archived records, not reconstructed.

- Planning archive: `20261115_OpenCode_D_Plan三轮修订_原始.json`, 30 messages, session `ses_e251941e1ffeDWHJBKLTUdD4cy`, agent `papertrace-plan`. SHA-256 `938bfc48fa0cfcde254051aae2732e52ba7502d5547127b9ae1f0ef345f62fb8`.
- Repair archive: `20261124_OpenCode_D_Duplicate_Sent_Fix_Session.jsonl`, 98 JSONL events, agent `papertrace-build-D`. SHA-256 `5a77caec23d0c5e089438d4fb36960a0368dc6dd7aec859275f6a4120b6684ae`.
- Actual instruction: [sent OpenCode prompt](20261124_OpenCode_D_Duplicate_Sent_Fix_Prompt_EN.txt).
- Context: [implementation and verification record](20261124_OpenCode_D_Duplicate_Sent_Fix_Submission_EN.md), [focused verification](20261124_D_Duplicate_Sent_Fix_Verification.json), [earlier PR #43 verification](20261124_PR43_Malformed_Accounting_Verification.json).

## 1. Planning session: requirements and boundary (15 November)

| Moment | Evidence | Action and reason |
|---|---|---|
| Requirements classification | Planning archive msg 16 §1.1 and §2.2; `docs/req/requirements.yaml` entries FR-D-01 to FR-D-03, INV-01 to INV-06, COST-01, QA-01 | The plan classified "no accepted evidence means zero generation calls" as FR-D-01 enforced by D's own front gate, with INV-01 as the invariant and COST-01/QA-01 as supporting quality and cost checks. Every proposed test was tagged with the requirement or invariant it verifies before the test list was approved. The student approved the narrowed test-preparation scope on 17 November. |
| Architecture boundary and alternatives | Msg 16 §1.1 ("why this must be D's job and not let PaperQA2 refuse"); `docs/architecture/adr/001-architecture.md` §3; [evaluation table](../../PaperTrace/docs/architecture/evaluation-table.md) | The session argued that D must stop the request before the B gateway, because upstream `aquery` builds the model first and may back-fill evidence. That boundary is D's contribution to the team-level comparison of O1–O5; the full option table and the reasons for rejecting the CLI wrapper, the core rewrite, and the multi-user service are team artifacts, not products of this session. ADR-001 records O2 as proposed and still awaiting student approval, so this annotation does not claim the comparison was approved. |
| Plan revision after an instruction change | Raw messages 18 to 21 and 24; AI-use log entry for 17 November | A mid-session instruction change invalidated the first plan. The revised plan removed eligible-path generation, outcome parsing, budget and release work from the slice, and kept only the zero-generation gate. The narrower scope was then approved; the earlier draft was not implemented. |

## 2. Repair session: implementation and verification (24 November)

| Moment | Evidence | Action and reason |
|---|---|---|
| Before coding | Sent prompt and GitHub review `6033407385` on PR #49 at `476fbae91d6d56988bdfd89c5c3004c49b05f44a` | The supervising student authorized the narrow repair. A separate reviewer approved the test version before coding. The approved behavior preserved validated accounting when duplicate sent evidence caused a draft rejection. |
| Scope given to OpenCode | Sent prompt | The supervisor restricted edits to `generation.py` and `b_gateway_adapter.py`. The prompt required duplicate evidence to remain a failure and required the outcome to distinguish an observed count, explicit zero, unknown, and absent accounting. The supervisor reserved verification for a separate run. |
| Permission refusals | Raw lines 7, 23 and 24 | The runtime denied two reads and rejected a shell request in non-interactive mode. The record identifies these events as runtime decisions. |
| Implementation | Raw lines 46–79 and 82–85 | OpenCode edited the two D files with native tools and inspected the changes. Lines 46 and 82 show completed edits to `generation.py` and `b_gateway_adapter.py`, respectively. |
| Return and verification | Raw line 97, then focused verification and implementation record | OpenCode returned its summary. Codex ran the separate focused verification. All six regression tests passed. The implementation remained subject to independent source review. |
| Independent implementation review | GitHub review `6037341203` on PR #50 at `8f0866675157b3e8fdce264ba3cd6e65e8e3892f` | The reviewer approved the exact implementation commit. The test approval check subsequently passed. |

## 3. Design revision driven by test evidence (#43 → #49 → #50)

A replay against #43 `c36ad0bffb5b7e7d0465e0b7309e14d2098c400d` reported the same evidence ID twice. D rejected the draft with `RESULT_SHAPE_INVALID`, but the failed call returned no result object, so the attempt count that had just been observed was lost. The refusal was correct; the diagnostic record was not.

The repair was re-scoped as a test-first change. Six cases were approved on #49 before any source edit:

| Approved case | What it pins | Result on #43 | Result on #50 |
|---|---|---|---|
| `test_rejected_gateway_result_retains_valid_accounting[observed]` | one observed attempt survives rejection | failed (lost) | passed |
| `...[zero]` | an explicit zero is not confused with unknown | failed (lost) | passed |
| `...[unknown]` | `None` survives as unknown | failed (lost) | passed |
| `test_rejected_gateway_result_does_not_invent_accounting[absent]` | absent accounting stays absent | passed (control) | passed |
| `...[boolean-count]` | `True` is not accepted as a count | passed (control) | passed |
| `...[blank-provider]` | blank provider is rejected | passed (control) | passed |

The design change was not to weaken the rejection. #50 keeps `RESULT_SHAPE_INVALID` and empty body, sent and cited sets, and moves the validated provider, model and attempt count into a separate `outcome.accounting` field. The three valid-accounting cases that failed on #43 pass on #50, and the three controls still pass. The E-side replay then preserved `1`, `0` and `null` through save, reopen and default export.

## 4. Coverage of the required pipeline

| Pipeline stage | Where it appears | Coverage in these records |
|---|---|---|
| Requirements classification | Planning archive msg 16 §1.1 and §2.2; `docs/req/requirements.yaml` | Full: the behaviour, the invariant and the non-functional checks were classified before the test list. |
| Architecture candidates and evaluation | Msg 16 §1.1 boundary argument; team ADR-001 §3 and evaluation table | Partial: the boundary decision is argued here, but the O1–O5 comparison is a team artifact, not a product of this session. |
| Plan approval before code | 17 November test-preparation approval; PR #49 review `6033407385` | Full: the test version was approved before any source edit. |
| Build | Raw lines 46–85 | Full: two files, within the stated scope. |
| Verification compliance | Six approved cases; 259 D/C tests; 451 B-side checks; PR #50 review `6037341203` | Full for the offline and component scope; real-provider evaluation is separate. |
| Architecture revision from test evidence | #43 → #49 → #50 | Full: the rejected-accounting gap changed the failure-path design. |

The one weak stage is candidate evaluation. If no other transcript shows the generation and comparison of architecture options, the team's collective D5 evidence will rely on the written ADR rather than a recorded session.

## Coverage and remaining work

This pair of annotated sessions covers requirements classification, the boundary argument behind the architecture choice, plan approval before code, a scoped implementation, verification, and one design revision driven by test evidence. It does not cover the team's full option scoring, the real-provider evaluation, or the public page wiring; those are recorded elsewhere or remain open. The student's factual review of this annotation and the final file naming (`<student-id>-<student-name>.md`) are still pending.
