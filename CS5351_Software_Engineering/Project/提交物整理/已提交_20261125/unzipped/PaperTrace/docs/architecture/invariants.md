# Invariant Register (INV-01–INV-08)

> The invariants are zero-tolerance design targets. Shared contracts cover data constraints. Runtime controls and monitors require applicable test evidence.

This table is the design baseline, and current implementation status is tracked in the [requirements registry](../req/requirements.yaml) and [Report.md](../../Report.md).

Page 5 of the course project brief requires source requirements, an enforcement component, a verification method, and a concrete operational fallback for each invariant. Page 6 requires tests that fail when an invariant is deliberately violated. [1] Governing constraints are in the [root blueprint](../../architecture-blueprint.md), requirements in `docs/req/requirements.yaml`, and the complete mapping in [trace-matrix.md](trace-matrix.md).

## INV-01 | Empty Approved Set, Zero Generation Calls

- **Source requirements.** INV-01, FR-D-01, COST-01.
- **Rule.** Without human-accepted evidence for the current `(snapshot_id, question_id)`, D abstains immediately. Model factory initializations, SDK attempts, and HTTP attempts must all be zero. An LLM cannot determine whether evidence exists, and post-call `session.cost=0` cannot establish zero cost.
- **Enforcement.** D's pre-generation gate guards first. B's generation entry point rechecks permission. No upstream/SDK model objects before the D check.
- **Basis.** Upstream `aquery` constructs the model at `docs.py:602–607` and may retrieve evidence at `:615–623`. Empty-context abstention at `:649–654` follows both. The team must abstain earlier. [3]
- **Verification (planned T-INV-01).** Assert D is abstained for an empty ledger, all pending, all excluded, or accepted evidence from an old snapshot or other question. B entry/factory/SDK/transport spies all count 0. Valid accepted evidence reaches controlled generation. Deliberately remove the early D gate and require the spy to fail.
- **Runtime monitoring (pending).** Correlate `empty_approved_abstentions`, `model_factory_inits`, `sdk_attempts`, and `http_attempts` by request ID. Count every attempt.
- **Fallback on violation.** Stop generation and queued retries. Quarantine the draft as failed and block release. Show “No currently approved evidence. Human review required.” Revoke call permission and record a security event. Preserve costs already incurred. Recovery requires review and a new request. No automatic retry.

## INV-02 | Immutable Source Version and Identity

- **Source requirements.** INV-02, FR-A-01, FR-A-02, FR-B-01.
- **Rule.** Separate the document logical ID from the source-byte SHA256 version. `CorpusSnapshot.snapshot_id` binds the canonical inventory. Evidence ID binds snapshot/doc/version/locator/original text. All contracts are frozen. Modified originals, locators, or evidence text require new identity. Summary changes confer no identity. Human-visible locators must resolve to managed originals.
- **Enforcement.** A copies, verifies, and commits snapshots. B adapts original text and binds locators. Shared contracts validate hashes. D rechecks sources at release. Source or metadata changes create new snapshots and preserve old ones.
- **Basis.** Upstream `Context.id` derives from the question and summary prefix (`types.py:304–316`). PDF chunks guarantee only existing page ranges (`readers.py:92–143`). Neither establishes team source identity. [4][9]
- **Verification (planned T-INV-02).** Changed content at the same path creates a new version and snapshot. Reject altered evidence with a retained ID. Identical summaries from different papers remain distinct. Rebuild evidence on parser/locator changes. Preserve old original/snapshot hashes. Canonical JSON round trips and invalid ID tests are partial evidence and cannot prove file existence.
- **Runtime monitoring (pending).** `source_hash_mismatch`, `evidence_locator_unresolvable`, and `identity_reused_for_changed_content`. Log snapshot/representation fingerprints and omit absolute host paths.
- **Fallback on violation.** Isolate affected papers and evidence from retrieval and release. Prohibit substituting a “most similar passage.” Keep old snapshots read-only. Revalidate trusted managed originals, create new snapshots/evidence, and require review again. Mark damaged originals untraceable and avoid fabricated repairs.

## INV-03 | Human Review Authority

- **Source requirements.** INV-03, FR-C-01, FR-C-02.
- **Rule.** `EvidenceRecord` has no accepted field. Pending is the default without a valid `ReviewDecision`. Only an explicit action in the current human interaction can append a human decision. Model summaries, relevance, upstream IDs, and `actor_kind="human"` in JSON cannot establish authenticity. C projects by `(snapshot, question, evidence)`. Each effective change advances review revision/digest, including exclusion and reset.
- **Enforcement.** C command entry point, append-only ledger, and projection. Explicit UI form action with no auto-approval on load/refresh. D reads accepted status outside UI cache and model output.
- **Verification (planned T-INV-03).** “Already human accepted” candidate text, forged human payloads, automatic comparison, refresh, and session recovery cannot increase accepted. Test revocation/reset/repeated submission idempotency. Valid new actions advance revision/digest and preserve old ledger entries. The literal `actor_kind` check rejects invalid values and cannot prove a real click.
- **Runtime monitoring (pending).** `review_command_rejected`, `review_revision_changed`, `review_digest_mismatch`, operation deduplication IDs, and append counts. Use synthetic public identities.
- **Fallback on violation.** Disable workspace generation/release. Isolate suspect events, preserving bytes. Show last verifiable state read-only and exclude suspect entries from accepted. Require human re-review and corrective appends. AI cannot fix old decisions by editing them.

## INV-04 | Three Sets and Pre-Release Freshness

- **Source requirements.** INV-04, FR-D-02, FR-D-03.
- **Rule.** `citation_evidence_ids ⊆ sent_evidence_ids ⊆ approved_evidence_ids`. Derive approved from the current C ledger independently of the caller. At release, snapshot, question, review revision/digest, and sources must match generation start. Any change makes the result stale. Revocation followed by acceptance still invalidates the old revision even if set membership matches. New `PQASession` each turn, with only accepted sources in sent. No automatic retrieval.
- **Enforcement.** D pre/post gates, B deterministic serializer and per-turn alias mapping, D→E final single-writer critical section. Check raw citations before cleanup. E persists only D-verified states.
- **Basis.** Default serializer selects top-N/cutoff from contexts (`settings.py:1191–1201`). Original citation mapping traverses all session contexts and drops unknown keys (`types.py:480–515`). Session key presence and clean formatting cannot establish valid transmission. [5][4]
- **Verification (planned T-INV-04).** Block unknown, excluded, accepted-but-unsent, old-question, and old-snapshot citations. Trimming reduces sent. Document/review updates during generation cause stale status. Lock/recheck prevents changes between final check and E persistence from yielding release. Valid unchanged versions may release. Contract subset tests cover static sets only.
- **Runtime monitoring (pending).** `release_blocked` freshness/subset/source reasons, approved/sent/cited IDs, revision/digest, and `stale_generation_count`.
- **Fallback on violation.** Block unknown or unsent citations. Mark changed versions/reviews stale. No released finding or reapproval after cleanup. Retain draft and diagnostics for read-only audit. Require a new turn from current snapshot/ledger. No automatic regeneration or permission restoration.

## INV-05 | Preserve History Without Overwriting

- **Source requirements.** INV-05, FR-E-01, FR-E-02, FR-A-02.
- **Rule.** Reports, snapshots, evidence, and review events preserve historical sources and decisions. New answers or versions create new records. Superseded status is appended or derived, preserving old report text/hash. Viewing history cannot constitute current release without new permission.
- **Enforcement.** A immutable snapshots, C append-only ledger, and E save/load/export. Mutable `PQASession` pickle cannot be the sole history source.
- **Verification (planned T-INV-05).** Record R1 hash → new snapshot/report/re-review/export → R1 bytes/hash unchanged. Reject different content for the same report ID. Simulated interruption leaves no new record treated as complete. Old schemas cannot migrate silently in place.
- **Runtime monitoring (pending).** `historical_write_denied`, `record_hash_mismatch`, `report_commit_failed`, and superseding relationships. Omit private model reasoning.
- **Fallback on violation.** Put reports in read-only mode and stop new releases and “currently valid” export labels. Isolate conflicting files. Restore verifiable backups to separate repair copies and record incident. Preserve old paths. Mark corrupt and untraceable if no trusted copy exists.

## INV-06 | Default Deny for Code, Data, and Tools

- **Source requirements.** INV-06, SEC-01, GOV-01, GOV-04.
- **Rule.** Coding agent starts with no read/write access. Explicit allowlist by role/path/command. Deny frozen code, real credentials, personal paths outside repo, human rules, pushes, and live model calls by default. Runtime model sees only data permitted for this turn and lacks shell/file/review/budget powers. Contract validity confers no caller permission.
- **Enforcement.** Actual OpenCode configuration and tool boundary for development. B outbound/path policy and A/C/E data-directory allowlists for product. CI structural/permission diff and human reviewer as backstop. See [permission-model.md](permission-model.md).
- **Verification (planned T-INV-06).** Each role exercises one valid access and denied out-of-scope reads/writes, path traversal/symlink escapes, frozen-file writes, personal-path reads, git push/model commands. Positive and negative logs must come from execution. Use synthetic sentinels in place of credentials.
- **Runtime monitoring (pending).** `permission_denied`, role/path class, command class, and policy hash. Avoid echoing secrets or full private paths.
- **Fallback on violation.** End tool/session, revoke write/network permission, preserve minimal event, and halt merge. After human diff review, revert only confirmed agent changes. Do not use `git reset --hard` to discard others' work. Holders rotate potentially exposed secrets. AI must not inspect secrets to investigate.

## INV-07 | Hard Budget Cap and Constraint Reinjection

- **Source requirements.** INV-07, COST-01, FR-D-03.
- **Rule.** Default per AI call is input ≤12,000 tokens, compact from ≥9,000, output ≤2,000. Use stricter limits for smaller windows. Count all templates/framing in final payload. Recheck identity, standing constraints, and authorization IDs after reinjection. Compaction creates no provenance, decisions, or recovery state. Require approved spending, attempt count, and deadline before outbound calls, and fresh authorization for retries.
- **Enforcement.** D context plan/budget and B factory, SDK, and final transport adapter. B retrieval embedding and summaries obey input and spending policy as well as answering.
- **Basis.** Default serializer has no hard token cap. `PQASession.add_tokens` counts retrospectively. Neither can serve as pre-call budget gate on its own. [5][4]
- **Verification (planned T-INV-07).** Exercise 8,999/9,000/12,000/12,001 and oversized questions/material. Match post-compaction constraint hash, authorization IDs, and sent. Exhausted budget/deadline allows no new factory/SDK/HTTP attempt. Missing usage is never 0. Transport spy detects unexpected internal retries. Measure exact boundaries with approved tokenizer version.
- **Runtime monitoring (pending).** Input/output cap, tokenizer/version, assembled token count, constraint hash, compaction count, reserved/actual/unknown cost, attempt counts, and deadline.
- **Fallback on violation.** Reject before outbound. Suggest narrowing question/evidence or requesting budget again. If provider exceeds output or cost is unknown, stop later attempts, mark usage/cost unresolved, and quarantine draft. Do not switch models or truncate excess output to claim compliance.

## INV-08 | No Untrusted Pickle Index Imports

- **Source requirements.** INV-08, FR-A-01, FR-B-01, SEC-01.
- **Rule.** MVP builds controlled representations from authorized originals only. Reject third-party, shared, downloaded, or unknown-origin pickle, compressed indexes, and arbitrary executable objects. JSON still needs schema/version/path/size validation and must exclude callable parser/FQN settings that turn data into code. Check paper and parser licenses separately.
- **Enforcement.** A entry format allowlist and license checks. B exposes no SearchIndex import. E exports data only and does not turn bundles into executable indexes. CI scans controlled paths.
- **Basis.** Document loader at `agents/search.py:86–93` and mapping loader at `:242–257` can both unpickle. Changing document storage to JSON leaves mapping risk. Main and PyMuPDF subpackage license declarations differ. [7][10][11]
- **Verification (planned T-INV-08).** Reject harmless sentinel `.pkl`, fake `.zip`, callable JSON config, and path traversal at entry. Spy asserts loader was not called. Valid self-written TXT/PDF reaches parser. **Do not execute malicious pickle PoCs** or rename extensions to bypass validation.
- **Runtime monitoring (pending).** `index_import_denied`, `unsafe_artifact_rejected`, and format/schema/provenance class. Log rejection without first reading the rejected object.
- **Fallback on violation.** Reject before load and isolate import. No automatic extraction, migration, or unpickle. Request authorized originals to rebuild representations. If loading already occurred, stop process and release immediately and have humans handle the local security incident. Do not rerun to see if it is safe.

## Common Break-Test and Recovery Requirements

T-INV-xx are early design identifiers. See the trace matrix for planned acceptance and evidence scope. Each invariant needs a valid control and at least one negative case expected to fail. Corrupting the test or removing the guard cannot demonstrate success. Tie results to commit, fixture, policy, and model/replay identity. Recovery must preserve failures and cannot broaden permissions, switch models automatically, or fabricate approvals. Apply the concrete fallback first, then ADR, human review, and regression. “Fix bug” is insufficient as an operational response.

## Sources

[1] urn:sha256:6af742d3cbc0973b056a084ba54ff413a5885b1bb4d6a97b0b08b93f64f2ef7e — CS5351-2026-2027-project.pdf (local verbatim extraction, 10 pages)
[3] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/docs.py — Pinned baseline src/paperqa/docs.py
[4] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/types.py — Pinned baseline src/paperqa/types.py
[5] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/settings.py — Pinned baseline src/paperqa/settings.py
[7] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/search.py — Pinned baseline src/paperqa/agents/search.py
[9] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/readers.py — Pinned baseline src/paperqa/readers.py
[10] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/pyproject.toml — Pinned baseline pyproject.toml
[11] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/packages/paper-qa-pymupdf/pyproject.toml — Pinned baseline PyMuPDF subpackage license declaration
