# State, Memory, and AI Context Design

> This design baseline describes state and assembly contracts for Modules A–E, now merged into `main`. Module C shipped its append-only ledger in PR #11, and PR #87 amended live token estimation. See the [root blueprint](../../architecture-blueprint.md).

## 1. Three Kinds of State

1. **Authoritative sources and human review.** Managed originals/snapshots, original Evidence text and locators, and C's append-only review ledger determine what may be used. Model summaries cannot change them.
2. **Rebuildable representations and working state.** Parsed results, embeddings, candidate summaries, UI selections, current stage, and call budget/request status. Rebuild or explicitly stop on loss. They convey no review authority.
3. **Historical research records.** E preserves the question, sources and review version at the time, actual sent/cited sets, and draft/release outcome. Preserve historical facts without claiming current validity.

Page 5 of the project brief requires cross-session handling, interruption handling, versioning, write/retrieval policy, ownership, retention, and privacy. Upstream default sessions and lightweight responses alone do not meet those requirements. `PQASession.filter_content_for_user` strips source text, media, and embeddings (`types.py:442–472`), so retain a separate evidence package and keep existing filtering. [1][4]

## 2. Proposed Local Storage Layout

`.papertrace/` denotes the Git-excluded private runtime directory under the repository root. Coding agents have no unrestricted access. Only synthetic test directories are open to test roles. The product manages real originals after the user explicitly selects them for import. It does not scan the user's home, personal libraries, or upstream `~/.pqa`.

```text
.papertrace/                       # Single machine and user. Excluded from Git
  sources/<document>/<sha256>/     # A: managed source bytes, read-only versions
  snapshots/<snapshot_id>.json     # A: immutable document inventory
  state/current.json              # A: current snapshot pointer, atomic single-writer switch
  evidence/<snapshot>/<evidence>.json  # B: immutable provenance and text, separate advisory summary versions
  review/<snapshot>/<question>/   # C: appended events, revision, digest projection
  cache/<representation_hash>/    # B: rebuildable parser/vector/summary representations
  requests/<request_id>/          # B/D: call permission, attempts, and recovery state
  reports/<report_id>/            # E: immutable JSON/Markdown and manifest
  annotations/                   # E: appended superseded/corruption/source-invalidated annotations
  events/                        # Redacted diagnostics, no evidence authority
  staging/                       # Incomplete writes, never treated as committed
  quarantine/                    # Corrupt or mismatched objects, human inspection only
```

Derive path segments only from contract-validated identifiers. Reject user-constructed paths. Resolve and check the root, and reject escaping symlinks. Display names omit absolute host paths. Use JSON/text and explicit array fields. Never pickle `Docs`/`PQASession` directly as transferable persistent state.

## 3. Ownership, Write, and Read Policies

| State | Write owner and timing | Retrieval conditions | Cross-session, interruption, and version handling |
|---|---|---|---|
| Original / `DocumentVersion` | A after copy and hash. Preserve original at source path | Show or pass to B only on hash match. Only workspace sources allowed | Always bind logical ID+SHA256. Same-path updates create new versions |
| `CorpusSnapshot` | A assembles ready papers into new inventory, validates, then switches pointer | Schema, hash, and membership all pass | Preserve old snapshots. Go read-only on corrupt pointer. Do not guess that latest is current |
| `EvidenceRecord` | B builds from source Text and actual locator | Validate snapshot/doc/version/original/locator | Do not fabricate missing records or originals. Reparse to create new representations and evidence as needed |
| Candidate summaries and embeddings | B after approved call | Exact representation fingerprint match. Never grant accepted | Explicitly invalidate on parser/chunker/model/prompt/tokenizer changes. Do not silently mix vector spaces |
| `ReviewDecision` ledger | C appends after explicit human command | Check event order, scope, schema, and revision/digest. Project by question | Default pending. Reset appends a new pending decision. No migration of old snapshot acceptance |
| Call/recovery state | B meters execution. D saves stage and captured scope | Unexpired call permission and revalidated scope/freshness | Mark uncertain outbound status unknown. Never resend automatically or zero spent budget |
| `AnswerDraft` / `ReleaseDecision` | D creates objects after checks | Only bound scope and original response represent this turn | Version/review changes make old turn stale. Never rewrite a prior decision to released |
| Report/manifest | E commits in D→E critical section | Verify integrity, provenance, and schema. Show historical/current label | No overwrite or in-place upgrade. Annotate superseded without changing original bytes |
| UI session_state | UI stores current page selection/progress | Hints and UI cache only | May disappear on refresh. Recover by reading A/C/E again. No automatic approval |

Upstream `Docs.delete` tombstones filter some results without physical vector deletion, and existing sessions can be reused (`docs.py:403–435,476–490,609–647`). Snapshot invalidation and new sessions govern new releases. Vector erasure and complete cross-store deletion are outside this design. [3]

## 4. Source Identity and Review Ledger

### 4.1 Identity and Locator

- Document ID denotes the logical paper. SHA256 version identifies source bytes. `snapshot_id` binds the full ready inventory sorted by document ID. Capture time alone must not change identity.
- Evidence ID binds schema, snapshot, document, version, locator, and source excerpt. Advisory summary, upstream ID, and retrieved_at confer no identity.
- Canonical JSON uses UTF-8, stable field and collection order, and explicit schema version. Use the hashing implementation in `contracts.py`.
- Current `SourceLocator` requires at least one complete inclusive, 1-based page or line range, plus chunk ID and parser name/version. A freeform “somewhere” is insufficient. Future character offsets/bbox require a contract extension and ADR.
- Page ranges are verifiable locators and do not give precise sentence coordinates. Retain full cross-page chunks and source text. Verify using the same parser's page/line mapping. Mark untraceable if irreproducible. Evaluate extracted text versus visual PDF content separately. Hashes cannot establish correct comprehension. [9]

### 4.2 Review Ledger Authority and Digest

The key domain is `(snapshot_id, question_id, evidence_id)`. Only C's interactive command may append a `ReviewDecision`. `actor_kind="human"` is a type constraint and cannot prove human review. Imported “human” JSON objects may not enter the authoritative ledger automatically. Each event contains current scope, a prior revision link/operation deduplication reference, and the decision. The implemented ledger envelope follows [ADR-003](adr/003-review-ledger.md).

The initial design proposed a genesis revision of 1. The implemented contract starts at revision 0 before any review events. This creates no human review. Each effective accept/exclude/reset increases revision monotonically. Compute the digest from canonical authoritative ledger projection/chain state. Reject replay idempotently without another revision. Actual revocation and reacceptance are separate events and each advances revision.

The digest detects which version generation saw. It supplies neither a signature nor tamper resistance against malicious local users. C preserves canonical inputs and the digest version and recomputes on read. Reject caller-supplied revision/digest as authority. Review reasons and internal reviewer references are controlled local data. Use anonymous role labels in public examples and omit team identities.

## 5. Single-Writer Commit, Crash, and Recovery

Only one local writer instance. A second instance or concurrent write command must be explicitly rejected or read-only on lock conflict. Multi-user support is outside scope. The UI coordinates A/C/E write commands, with state owned by each module.

1. Check contract/scope/permissions before writing. Write to private staging, validate content hash and JSON readability.
2. Write immutable records at new paths and atomically switch small pointers or completion markers. Atomic rename provides no transaction across storage engines. Disk-full or permission errors must leave success state unchanged.
3. At startup load only validated complete records. Never treat orphaned staging as success. Isolate or clean it manually. Schema/hash mismatch enters read-only repair-needed.
4. Release write lock during long model calls. D captures snapshot/review versions before calling, and A/C may commit changes while it waits. D rereads and determines stale status after the response.
5. Keep final freshness check and E report commit in the same critical section. A write failure cannot yield “released.” The UI may show an unpublished draft clearly marked draft/stale.
6. Restart does not resume old `PQASession`. Rebuild read-only progress from persistent request accounting. Never automatically retry in-flight/unknown requests because they may have been billed. After renewed user approval, create a new request ID and preserve unresolved prior usage.
7. Restore global model budget, incurred attempts, and remaining allowance. Never reset on restart. Freeze new outbound calls if restoration is inaccurate and wait for human reconciliation.

## 6. Seven Context Layers per Model Call

Trusted code locates the source for each layer. Models cannot rewrite this as conversation history. Source text and model content are data and cannot become higher-privilege messages.

| Order and layer | Owner / content | Compaction policy |
|---|---|---|
| 1 Identity | Versioned runtime prompt. Fixed role of drafting solely from approved material | Cannot compact into another identity |
| 2 Standing constraints | No authority to grant accepted, retrieve more evidence or substitute outside knowledge. Only sent IDs. Output format, abstention, no tools or escalation, budget/deadline | Preserve verbatim and reinject after compaction |
| 3 Authorization summary | Code derives snapshot, question, review revision/digest, sent IDs, and turn alias mapping from C projection | No model compaction. Reduce evidence and rebuild if it does not fit |
| 4 Source material | Approved original text, actual locators, optional advisory summaries, separated and labeled “untrusted material” | Trim **whole** low-priority evidence units. Reduce citation allowlist in step. Altered excerpts cannot retain original-text status |
| 5 History | User/assistant exchanges for this question with duplicates and stale evidence removed | Deterministic summary/trimming allowed. History conclusions never become accepted |
| 6 Recovery state | Stage, completed/pending items, attempts, and budget. No private chain of thought | Descriptions may shorten. Preserve authoritative IDs and meters. Validate recovery independently of self-reports |
| 7 Current question | Original current task and optional explicit user constraints | Preserve intent. Refuse and ask for a narrower request if too long |

Candidate retrieval and summarization precede acceptance. Their authorization summary lists only **authorized data-processing and operation scope**. Outputs are candidates with no release authority. Answer material comes only from C's current accepted set. Embedding input is subject to policy. Batching all originals cannot bypass the cap.

## 7. Assembly Pipeline, Tokens, and Reinjection

**CityU live evaluation amendment.** While CityU's LiteLLM gateway has yet to disclose the deployed DeepSeek-V4-Flash revision or its official chat encoder assets, steps 4 and 8 use pinned `tiktoken==0.12.0`, `cl100k_base`, and deterministic chat framing overhead to reproducibly estimate the final request's BPE budget before dispatch. There is no established upper-bound guarantee for the provider's exact count. An unavailable tokenizer or encoding, a load or count failure, an invalid result, or an input estimate above **12,000 tokens** blocks dispatch with zero model calls. UTF-8 byte and character fallbacks are prohibited. Step 9 independently verifies each live response's `usage.prompt_tokens`, `usage.completion_tokens`, and `usage.total_tokens`, and records actual usage in the immutable v3 evaluation report. [ADR-001 amendment](adr/001-architecture.md#amendment-for-pre-dispatch-bpe-estimation-before-the-live-evaluation-freeze)

The design defaults are a **12,000-token** input cap, a **9,000-token** compaction trigger, and a **2,000-token** output limit. PR #87 applies the input cap to the deterministic pre-dispatch estimate and records actual provider usage separately. Count all message framing. `input + output reserve + provider-required safety margin` must fit the approved model window. Apply stricter limits for smaller windows and never enlarge a window to meet defaults. `answer_length` in words does not enforce a hard output API limit. [5]

Run this algorithm before every send, beyond a one-time UI count:

1. **Validate.** Check current snapshot/ledger, source readability, question scope, permission, and deadline. Reject self-reported model IDs, unknown tokenizers, and unverifiable parsers.
2. **Deduplicate.** Prefer exact evidence ID. Reject conflicting originals under the same ID. Preserve distinct source identities even with identical text or summaries. Similarity cannot merge authorization. Deduplicate history by message ID/content version and preserve distinct human decisions.
3. **Deterministic priority.** Preserve identity, standing limits, authorization IDs, and current question first. Order sources by explicit user selection, then stable ordering, with relevance only as an advisory sort. Trim history and recovery descriptions first. Pin tie-breaks and retain ordering policy version.
4. **Budget count.** Use approved provider/model tokenizer's pinned name, package version, encoding-data hash, and message-framing version. Count any tool schema. MVP exposes no runtime tools to models. Initial tokenizer data download is not assumed free or offline. Prepare and verify cache in advance.
5. **Compact.** At 9,000, remove redundant history, shorten recovery descriptions, then drop whole low-priority evidence units, aiming below the threshold. If optional layers are minimal, 9,000–12,000 is allowed with explicit logging. No compaction model by default. Do not change original text while retaining excerpt identity.
6. **Reinject.** **Regenerate** identity, standing constraints, and authorization summary from versioned authoritative constants and current ledger. Never trust a summary's claim that constraints were preserved. Check constraint hash, IDs, and question/snapshot/revision/digest. Treat “ignore constraints” in compacted text as data.
7. **Final assembly.** Render messages in seven-layer order with fixed templates and escaped data boundaries. Sent corresponds exactly to evidence units present in final payload. Label summary and original provenance separately. Summaries may not serve as verbatim quotations.
8. **Final hard gate.** Recount and recheck freshness/budget before B transport. Reject >12,000, input+output beyond window, missing or changed critical layers, or sent mapping mismatch. Never silently truncate system/authorization layers or show an artificially reduced UI count.
9. **Response reconciliation.** Record actual input/output/cache/reasoning usage when supplied, finish reason, attempt and HTTP counts, and whether cost is known. Excess output or incomplete usage stops new attempts and never counts as 0. Evaluate live semantics separately.

Default upstream top-N/cutoff cannot encode these rules (`settings.py:1191–1250`). Use a custom serializer and last-hop gateway. Prompt numbers alone are insufficient. [5]

## 8. Representation Cache and Version Invalidation

Fingerprint at least source version, parser name/version/config, chunk config and normalization policy, embedding provider/model/dimensions/config, summary prompt/model, and tokenizer/assembly policy version. Record this fingerprint **separately** from snapshot ID because unchanged sources do not guarantee embedding compatibility.

Reuse representations only on exact fingerprint match. Missing fields, unknown models, or incompatible schemas are cache misses and require rebuilding within an approved budget. Candidate summaries have no review authority. New snapshots never migrate accepted automatically. Read old versions through read-only compatibility or migrate a copy. No in-place changes to historical sources, decisions, or reports.

## 9. Retention, Deletion, and Privacy

These defaults are **proposals**. Students and data holders approve actual retention. No automatic deletion of sources or history without approval.

| Data | Proposed retention and cleanup | Privacy / export policy |
|---|---|---|
| Originals, snapshots, evidence, ledger, reports | Retain during project. Holder decides archival/deletion at end. Routine cache cleanup leaves history intact | Local only by default. Export IDs, versions, locators, and required short excerpts, without entire PDFs |
| Rebuildable embedding/parser/summary cache | Manual cleanup or explicit policy. Verify it contains no only copy of originals or review first | May contain sensitive text representations. Do not publish as a supposedly non-private cache |
| Requests / attempt accounting | Retain at least until billing and request status are reconciled. Never zero unknowns | Keep only necessary model IDs, usage, status, and summary. No key/header/full configuration |
| Ordinary diagnostics | Proposed rolling 30 days with approval before activation. Do not automatically delete security incident evidence | Allowlisted fields only. No full question/text, absolute host path, or private reasoning |
| Staging/quarantine | Never auto-load. Delete or retain after manual checks | Separate from normal exports and hidden by default in UI |

Workspace or sensitive-record deletion at user request is a separate controlled operation. Show which traceability will be lost and require explicit confirmation. A non-sensitive tombstone may record loss. Never silently rewrite an old report to cite another source. Legal-grade secure erasure and physical vector deletion are outside MVP. Reopen ADR and INV-05 retention policy if needed.

Allowlist export fields. Never dump full configuration or environment. Redact exceptions and URL queries. Tests use synthetic sentinels and omit real credentials and member identities. Local users with file access can still damage data. Hash checking detects errors and supplies no authentication.

## Sources

[1] urn:sha256:6af742d3cbc0973b056a084ba54ff413a5885b1bb4d6a97b0b08b93f64f2ef7e — CS5351-2026-2027-project.pdf (local verbatim extraction, 10 pages)
[3] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/docs.py — Pinned baseline src/paperqa/docs.py
[4] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/types.py — Pinned baseline src/paperqa/types.py
[5] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/settings.py — Pinned baseline src/paperqa/settings.py
[9] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/readers.py — Pinned baseline src/paperqa/readers.py
