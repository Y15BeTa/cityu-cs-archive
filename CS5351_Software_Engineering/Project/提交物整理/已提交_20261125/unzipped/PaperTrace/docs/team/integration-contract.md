# PaperTrace Integration Contract and Contract Change Process

## 0. Authority and Current Stage

This is the **semantic handoff contract** for the five modules, used for requirements and test approval and later implementation. This round establishes only shared contracts, synthetic fixtures, and offline gates. **Functional calls and orchestration are not implemented.** This document creates no additional shared models and does not present proposed ports as callable.

See [`../ci/gates.md`](../ci/gates.md) for gate definitions and actual run status. The module brief cases and interaction tables here specify the implementation contract and do not establish execution or a pass.

- The authority for types, fields, enums, serialization, and identity algorithms is `src/papertrace/contracts.py` and its shared tests and canonical fixtures.
- The authorities for requirements and invariants are `docs/req/requirements.yaml` and `docs/architecture/invariants.md`. Architecture and permissions follow `architecture-blueprint.md`, the ADRs, and the permission model.
- If prose conflicts with the actual shared contract, use the **approved contracts file** for the program interface and log the conflict immediately. The invariants must still hold. If a field needed to enforce a safety rule is missing, block the affected integration or release and follow Section 8. Do not add hidden compatibility fields or default approvals in module code.
- This page preserves the numbering and meaning of `INV-01`–`INV-08`, `QA-01`, `PERF-01`, `COST-01`, `SEC-01`, and `GOV-01`–`GOV-04`. Module tests use these IDs to align with the registry.

## 1. Module Ownership, Allowed Dependencies, and UI Boundary

| Module | Authoritative ownership | Exposed outputs only | Prohibited actions |
|---|---|---|---|
| A `library` | Logical document identity, content versions, import state, snapshots | Version-pinned CorpusSnapshot and restricted file access or status information | Directly import `paperqa`, report partial failure as a complete library, or approve evidence for C |
| B `retrieval` | PaperQA2 mapping, retrieval, and underlying controlled-generation adapter | EvidenceRecord and the neutral generation port's raw output, actual sent evidence, and citation mapping | Produce human accepted state, release answers, or pass mutable Docs/PQASession across modules |
| C `review` | Human decisions and append-only review ledger | ReviewDecision collection, replayable revision/digest, and effective decision projection | Approve automatically from AI scores, overwrite historical decisions, or modify document versions |
| D `answer` | Approved/sent/cited sets, call authorization, context policy, deterministic release gate | AnswerDraft, ReleaseDecision, and check reasons | Directly import `paperqa`, retrieve unreviewed evidence, or substitute model self-assessment for the gate |
| E `reports` | Research history, traceable storage, and export | Research records and exports bound to the original snapshot/ledger/draft/release | Regenerate answers, upgrade a blocked draft to released, or write back to the ledger |

**Only B may import `paperqa` in new team source.** This constraint leaves imports within the frozen upstream source as they are. Do not edit upstream for a structural check. D owns answering. B maintains the third-party adapter and calls, while D determines approved inputs, budgets, prompts, and release. B has no approval or release authority. A/D may verify upstream behavior using the exact read-only paths listed and approved in the current Plan, without directly importing or calling upstream.

Do not call other modules by importing their private implementations. Future application orchestration passes shared models through dependency injection or neutral ports and coordinates ordering and consistent reads. The relevant functional owner proposes each port and obtains Plan approval. **This round does not preimplement a large cross-module service.** For example, D offline tests can inject a fake generation port before B is finished.

The UI displays state, collects actions, and invokes application orchestration.

- Each owner's view lives in their module directory and accepts neutral inputs and commands without duplicating the approval state machine.
- A's first wiring PR connects navigation and dependency injection. The approved plan for that PR specifies actual entry point and orchestration paths. Other contributors do not edit the same entry point concurrently.
- Review and release constraints must still apply to direct service calls that bypass disabled UI buttons.
- Streamlit session state may cache display state only. It cannot be the authoritative ledger, snapshot, or ReleaseDecision.

## 2. Semantic Responsibilities of the Five Shared Models

This table describes semantics. Implementations must read field names and validators directly from contracts.

| Model | Producer → consumer | Required semantics | Rejection or invalidation |
|---|---|---|---|
| `CorpusSnapshot` | A → B/C/D/E | Separate logical IDs from SHA256 content versions. Snapshot content hashes are stable. `documents` contains only `status="ready"` DocumentVersion objects and does not change in place with the current library. Failures and in-progress items stay in A's import records | File content differs from its version, source is inaccessible, workflow forbids incomplete batches, or identity cannot be verified |
| `EvidenceRecord` | B → C/D/E | Bind snapshot, doc, version, locator, and verbatim text. Summary and relevance are advisory. Apply the shared algorithm to those five inputs for the stable evidence ID | Foreign snapshot, missing version, absent or unverifiable text or locator, or identity hash mismatch |
| `ReviewDecision` | C (human operations only) → D/E | Append accept, exclude, or reset-to-pending events scoped to snapshot, question, and evidence. Preserve history. Ledger revision/digest must be replayable. No decision means pending. Validating `actor_kind="human"` does not prove authenticity | Non-human source, out-of-scope evidence or question, write conflict from stale revision, or replay digest mismatch |
| `AnswerDraft` | D (via B's underlying call) → release check/E | Bind question, snapshot, review version, actual input evidence, and raw citation mapping. A draft has no automatic right to release | Unknown citation, context contamination, generation error or truncation, or related state change |
| `ReleaseDecision` | D's deterministic gate → UI/E | Explicitly record release eligibility and reasons, bound to the exact draft, snapshot, and review version. Exclude model self-assessment | Fail closed if the set relationships cannot be reproduced, freshness or identity checks fail, a call is unauthorized, or similar conditions apply |

Display labels may be “waiting/importing/ready/failed,” “pending/accepted/excluded,” or “draft/blocked/releasable.” Wire enums must use the actual contract definitions independently of localized UI labels.

Actual v1 values are `pending/accepted/excluded` for ReviewDecision with `actor_kind="human"`, `draft/abstained/failed` for AnswerDraft, and `released/blocked` for ReleaseDecision. Use `stale` as a block reason or display state only. All five models require explicit `schema_version=1` and reject unknown fields. Owners must keep information outside the five models, such as raw model replies, usage, representation fingerprints, and import failure lists, in approved ports or versioned record bundles. Do not add extra fields to frozen models.

### Identity and Digest Rules

1. A logical document ID represents the same document entry. SHA256 represents its file-content version. Filenames, titles, DOI, upstream MD5, and `dockey` cannot independently substitute for that version.
2. Snapshot identity comes from the content hash specified by the shared contract. Do not substitute current time, randomness, or a display index. Use the shared implementation for file ordering, canonicalization, and encoding. Do not create module-specific hash algorithms.
3. Evidence identity applies the shared hash algorithm to `(snapshot, doc, version, locator, verbatim text)`. Use source text, not model summaries. Changes to any meaningful source content should produce a new identity. Do not use a summary prefix as a stable ID.
4. `SourceLocator` requires a complete 1-based inclusive page or line range and `chunk_id`, `parser_name`, and `parser_version`. A chunk name alone is insufficient. A page range does not justify inventing precise sentence offsets. If upstream cannot supply verifiable lines, B should map controlled source text. If that is impossible, fail explicitly or review the contract first. Never fabricate line numbers.
5. A's policy must distinguish idempotent reuse from a new logical entry when importing duplicate content. Never silently overwrite history. Saved research records read their original versions without automatic migration to the latest snapshot.

## 3. Six Handoffs for Future Application Orchestration

These are **proposed interactions**. Approved plans must map them to minimal ports, inputs and outputs, errors, and testable call counts. The UI must not assemble five sets of mutable objects directly.

| Order | Caller / owner | Input | Output and required checks | Failure handling |
|---|---|---|---|---|
| 1 Prepare library | Orchestration → A, which calls B via a neutral ingestion port | Explicitly user-selected, allowed local files, human metadata, expected version | Per-file outcomes and a pinned snapshot. A decides library state and B only reports parsing/indexing | Keep the failure list, never expand silently into user directories, and do not mark incomplete batches complete |
| 2 Retrieve candidates | Orchestration → B | Pinned snapshot, question, approved retrieval configuration | Valid EvidenceRecord collection. All sources belong to the snapshot. Separate source text from summaries | Return “no evidence” for empty sets. Fail explicitly on errors and never automatically ask for an answer over the whole library |
| 3 Human review | View → orchestration → C | Evidence ID, human choice and reason, expected ledger revision | New ReviewDecision and revision/digest. Read back to confirm | Do not overwrite on stale revision conflicts. Preserve the form and require refresh and confirmation |
| 4 Controlled generation | Orchestration → D → B's neutral generation port | Pinned snapshot, human ledger for that version, question, approved evidence, context and budget policies | D records approved and records sent after final serialization. B builds a newly filtered session, runs only aquery, and returns raw output | Zero port calls when approved or sent is empty. Stop on unknown inputs, stale state, or budget errors without retrieving more evidence |
| 5 Release check | Orchestration → D, reading current tokens from A/C | Draft, actual input and raw citations, initial and final snapshot/review tokens | Deterministic ReleaseDecision. Only a passing draft can be a release candidate | Retain draft and specific block reasons. Do not delete unknown citations and then claim a pass |
| 6 Save/export | Orchestration → E | Immutable snapshot, evidence, ledger, draft, release, and required run metadata | Readable history and exports preserving version, state, and citation mapping. Release commit and token comparison share a consistency boundary | Explicitly report incomplete/blocked if the original version is missing. Never substitute the current library or present blocked as released |

B parsing, indexing preparation, and retrieval may incur separate errors or costs. A's import action cannot be assumed free or offline. Use fake ingestion/retrieval ports by default and make actual calls only once functional dependencies and live execution are approved.

## 4. Key B/D Call Constraints

Inspection of the frozen `src/paperqa/docs.py` showed that `aquery` may call `aget_evidence` again with empty contexts, `pre/post` may trigger additional model requests, sessions can reuse old contexts, and formatting handles unknown citations without proving semantic support. A prompt instructing the model to use only approved evidence is insufficient.

Future B adapters must execute within D's authorization boundary.

- Use `Docs.aadd` and `Docs.aget_evidence` for ingestion and retrieval. Do not use `agents.ask`, `run_agent`, autonomous CLI flows, or a fake agent, which can still call a real model.
- Use `Docs.aquery` for generation. **Create a fresh session containing only D-selected evidence each time.** Do not accept or reuse old sessions or the complete contexts from B's retrieval.
- Set `answer.get_evidence_if_no_contexts=false`, `prompts.pre=None`, and `prompts.post=None` explicitly. Omit old answers, unreviewed conversation history, and hidden background sources. Apply network and budget boundaries to other model roles and client initialization, even when a role is expected to be unused.
- D controls layered context, budgeting and trimming, constraint reinjection, and prompt version. B serializes under the approved policy and records source IDs and citation key mappings **actually sent in the final request**. Serializer ordering, cutoff, and `answer_max_sources` can shrink sent below approved, so a prefilter list is insufficient.
- B returns raw model output and citation mappings. D parses and verifies before formatting can remove unknown citations. Unknown keys must never be silently removed and then treated as uncited. Upstream `has_successful_answer` does not confer ReleaseDecision authority.
- B/D tests must capture sent content and show that excluded and pending excerpts are absent from requests. A fake that returns “OK” without observing inputs is insufficient.

## 5. Three Sets, Ledger Tokens, and Concurrent Invalidation

- `approved` contains evidence IDs scoped to the selected snapshot and question and effectively accepted by a human at the specified ledger revision/digest. Excluded and undecided IDs are omitted. Decisions from a different question cannot be reused directly.
- `sent` contains evidence IDs actually sent after budgeting, ordering, filtering, and serialization. If text from another source enters the body, block the request as a leak even without an explicit ID.
- `cited` contains the citations parsed from raw generation output and reliably mapped to IDs. Never map unknown citations to arbitrary approved IDs.

Release requires at least `cited ⊆ sent ⊆ approved` and the registry's other fit criteria. The relationship establishes provenance authorization and structure only. **It cannot prove that source text supports every natural-language claim.** Faithfulness, relevance, and safety escapes still require fixed-set semantic evaluations and human checks.

At generation start, capture `(snapshot content identity, ledger revision, ledger digest)`. Recheck at generation completion and at final save/release. Revision and digest must match a replay of the original ledger. A change involving only another evidence item still changes the overall review version.

To guard against changes between checking and saving, the approved orchestration must choose a consistency mechanism for the final release commit, such as compare-and-commit under a single-process lock or compare-and-swap with an expected token. Verify with controlled concurrency fixtures. Two ordinary reads without commit protection are insufficient. A/C/E provide necessary ports, D retains sole release authority, and the UI cannot substitute an `if accepted`.

If a token changes or a document is revoked, a source goes missing, the ledger conflicts, or parsing fails, retain the draft without releasing it. Require review or generation on the new version and never migrate old approvals automatically. Historical releases preserve the state and versions valid at the time. They may be displayed as different from the current version without modifying history.

## 6. Errors, Offline Isolation, and Observability

| Condition | Required caller/user feedback | Prohibited fallback |
|---|---|---|
| Partial import failure or file replacement | Failed items, current versions and completeness, allowed explicit retries | Use same-name cache and claim the entire library is complete |
| Empty retrieval or parsing error | Distinguish empty results from execution failures and retain source and phase | Enable an autonomous agent to search the web for answers |
| Ledger write conflict or non-human decision | Refresh and reconfirm, or reject invalid writes | Overwrite the newest decision or treat model advice as confirmation |
| Empty approved/sent | Abstention and reason, with zero model calls | Call a model to explain why evidence is missing |
| Timeout, rate limit, or exhausted budget | Failed phase, actual attempts and costs, and no draft release | Retry without approval or switch providers or models |
| Unknown citation or token change during generation | Specific block reason, with original draft and versions retained | Delete citations or fetch the latest ledger to release automatically |
| Missing history file or unsafe export target | Report incomplete records or reject the path while preserving the original | Read personal directories to recover text or overwrite unrelated files |

Log only allowed IDs, states, phases, versions, counts, and redacted errors. Source text, questions, and answers may be private. Store full run evidence in controlled research records. Do not print complete settings, absolute personal paths, or credentials by default. Do not import external pickle caches or inherit state from an actual `~/.pqa`.

## 7. Shared Fixtures and Integration Acceptance

Use canonical `test/fixtures/contracts/` fixtures first. Only wrapper `data` goes into shared models, and synthetic metadata cannot enter `extra="forbid"` models. Proposed module tests are `test/offline/test_library.py`, `test_retrieval.py`, `test_review.py`, `test_answer.py`, and `test_reports.py` (the last four in the same directory). Proposed module-specific synthetic materials belong in `test/fixtures/<module>/`. Confirm module scope once in Plan. Routine test and fixture creation within scope needs no per-file approval, while shared fixture changes still require affected owners' review. Do not change expected shared fixture outputs to accommodate implementation. Use the actual model or shared algorithm for identity and never hand-fill a plausible random hash.

Minimum cross-module scenarios follow.

1. Normal path with two candidates from one snapshot. A human accepts one and excludes the other. Only the approved item is sent and cited, and E reads back the same version.
2. Default pending with no review or only a high model score. D makes zero calls and E can store the failure reason without recording released.
3. Budget trimming makes approved larger than sent. A model citation to approved but unsent evidence still blocks release.
4. For unknown citations, retain raw output. Do not rely solely on the upstream-cleaned answer.
5. For mid-request revocation or replacement, change the document or write a new review revision. Do not release the old draft or overwrite history.
6. Reject identity tampering and cross-snapshot mixing, including same-name files with different content, reused evidence from other snapshots, incorrect locator or source hashes, and conflicting ledgers.
7. Exercise failure and recovery for a failed import item, retrieval error, model timeout, export path traversal, or existing-file conflict. There must be no implicit success or unintended overwrite.
8. Invoke services without the UI and enforce the same authorization and release checks. Use synthetic data throughout with zero external model calls.

Each case records the actual requirement/invariant ID, assertion, and evidence the test fails when the rule is violated. Offline fixture integration does not measure live model quality. See [../ci/gates.md](../ci/gates.md) for run entry points and actual gate status.

## 8. Contract Changes from Proposal to Reverification

Changes to fields or enums, hashing or canonicalization, default states, review authority, set relationships, ports, or exception semantics require more than verbal approval.

1. **Proposer opens a change record or follow-up issue.** Record contract version or commit, requirement IDs, reproduction, old/new serialized examples, affected consumers, compatibility or migration plan, and failure risks. If GitHub is unavailable, keep local discussions and diffs without inventing an issue URL.
2. **Notify all affected owners.** Obtain confirmation from at least the producer and all consumers. Changes to snapshot, review, or release safety semantics require an ADR and actual human approval by someone other than the author. Specify which fixture work can continue and which integrations must pause during the freeze.
3. **Approve tests before implementing.** Supply old/new canonical fixtures, compatibility or rejection tests for old formats, at least one negative case, and cross-module regression coverage. Rotate pre-implementation test approval, independent reviewer, and integration roles according to the work plan.
4. **Use a dedicated shared contract PR.** Minimize edits to contracts, schemas, fixtures and tests, affected requirements, ADRs, invariants, trace matrix, runtime policies, and this page. Specify the new version and treatment of old records. Keep large feature batches out.
5. **Synchronize in dependency order.** Merge the contract first, then have A–E update their mappings and tests. Default unsafe, incompatible historical results to blocked without automatically converting to accepted/released. Appoint a temporary shared-file editor and have other owners submit patches to avoid overwrites.
6. **Reverify and lift the freeze.** Run full offline regression and gates. If prompts or models are affected, add an authorized live fixed-set evaluation. Read back actual interfaces and records and obtain non-author approval before lifting the affected integration freeze. Record who approved which version and the evidence.

### Upstream Compatibility Fixes and the Fixed Baseline

Ordinary module PRs preserve the frozen PaperQA2 baseline, guarded by the existing `frozen_check` and its current fitness rule or comparison criteria. Necessary compatibility fixes require a separate ADR and human PR that explicitly updates the rule or comparison criteria, identifies affected source and owners, and runs negative tests and affected regression. Verbal approval alone cannot make current CI pass. Do not edit upstream directly in feature PRs, bypass the gate, or add a parallel authorization platform. A/D propose exact read-only upstream checks in their respective approved Plans. B-only continues to constrain imports and adapter placement in new source only.

Contract changes do not transfer long-term feature ownership. Rotating roles does not authorize an integrator to change another contributor's functional boundary without the author or required approval.
