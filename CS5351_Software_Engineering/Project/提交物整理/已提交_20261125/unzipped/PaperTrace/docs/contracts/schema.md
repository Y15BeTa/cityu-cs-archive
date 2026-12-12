# PaperTrace Shared Data Contract v1

**Status. The shared interface and offline structural validation are implemented. A–E functionality, the actual human review ledger, and actual release decisions are unimplemented.**

Implementation is in `src/papertrace/contracts.py`. See ADR-001 for architecture and QA-01 for requirements. The local data structures below provide partial support for INV-01 through INV-05, without establishing end-to-end compliance. Hermes performed initialization, which does not count as student OpenCode development or a course D5 transcript.

## 1. General Conventions

- All seven models use Pydantic v2 with `frozen=True`, `extra="forbid"`, and `revalidate_instances="always"`. Collections are tuples in memory and arrays in JSON. No mutable dict/list fields are stored.
- Every object, including nested `DocumentVersion` and `SourceLocator`, must explicitly supply `schema_version: 1`. Reject omissions, other versions, the string `"1"`, and the boolean `true` without silent migration.
- Timestamps must be timezone-aware and are converted to UTC after validation. JSON serialization uses UTC. Callers must pass timestamps explicitly, with no current-time default. Reject naive timestamps.
- `NonBlank` is a string containing at least one non-whitespace character. It applies no trimming, case conversion, or Unicode normalization.
- SHA-256 must be **64 lowercase hexadecimal digits** matching `^[0-9a-f]{64}$`. Reject uppercase characters, surrounding whitespace, and non-hex characters without automatic repair.
- `PositiveInt` is a strict integer `>= 1`. Reject booleans and numeric strings.
- `ReviewRevision` is a strict integer `>= 0`. Zero means no human review events and permits only abstentions, failures, or blocks. It cannot produce an approved draft or release. Actual ReviewDecision revisions still start at 1.
- Frozen objects and valid JSON establish neither authenticity, permission, nor cryptographic signatures. Avoid Pydantic bypass APIs such as `model_construct()` and `model_copy(update=...)` for untrusted inputs. Revalidate with `model_validate()` or `model_validate_json()`. A Python object itself cannot establish trusted approval.

### Identifier Rules

| Type / field | Exact rule | Meaning |
|---|---|---|
| `document_id` | `^doc-[a-z0-9][a-z0-9_-]{0,63}$` | Caller-assigned logical document ID, independent of content hash |
| `snapshot_id` | `^snap-[0-9a-f]{64}$` | Content-derived identity using the canonical JSON below |
| `evidence_id` | `^ev-[0-9a-f]{64}$` | Identity derived from the source text and locator as specified below |
| `question_id` | `^q-[a-z0-9][a-z0-9_-]{0,63}$` | Caller-assigned question ID |
| `answer_id` | `^ans-[a-z0-9][a-z0-9_-]{0,63}$` | Caller-assigned draft/run ID, independent of answer content |
| `reviewer_ref` | `^reviewer-[A-Z][A-Z0-9_-]{0,31}$` | Pseudonymous reference such as `reviewer-A`, with no signature or authentication value |
| `reason_codes` items | `^[A-Z][A-Z0-9_]{0,63}$` | Stable machine-readable reason code without arbitrary free text |
| `chunk_id` | `NonBlank` | Opaque parsed-chunk ID. A locator also needs a page or line range |

Validate identifiers as supplied. Upstream `Context.id`, summaries, document titles, and citation labels cannot become IDs that grant authorization.

## 2. Exact Fields

Every model below additionally requires `schema_version: Literal[1]`, omitted from the tables.

### `DocumentVersion` (A → B/C/D/E)

| Field | Type / requiredness | Constraint |
|---|---|---|
| `document_id` | `DocumentId`, required | Logical identity |
| `version_sha256` | `Sha256`, required | A should compute it from original file bytes. The contract checks format only |
| `title` | `NonBlank`, required | Display title, with Unicode allowed |
| `source_name` | `NonBlank`, required | Bare filename without a local path or URI |
| `status` | `Literal["ready"]`, required | Only ready versions enter shared snapshots |

`source_name` rejects `/`, `\`, `:`, `.`, `..`, and U+0000–U+001F / U+007F control characters. It grants no file access and provides no cross-platform filename sanitization. Import-in-progress and failure belong to future A internals. Do not represent them as ready in the shared model.

Content changes under the same `document_id` should yield a new `version_sha256` and snapshot. The contract does not automatically merge distinct logical documents with the same byte hash. Deduplication and file reads remain unimplemented.

### `CorpusSnapshot` (A → all modules)

| Field | Type / requiredness | Constraint |
|---|---|---|
| `documents` | `tuple[DocumentVersion, ...]`, required | Ready documents only, with unique logical IDs stored in ascending ID order |
| `created_at` | UTC aware datetime, required | Capture time, excluded from the identity hash |
| `snapshot_id` | `SnapshotId`, optional for automatic generation | An explicit value must match the canonical hash exactly |

A snapshot cannot contain two versions of one logical ID or repeat a version. An empty document tuple represents an empty ready corpus. It authorizes no scientific answer and establishes no append-only historical storage by A.

### `SourceLocator` (embedded in evidence)

| Field | Type / default | Constraint |
|---|---|---|
| `page_start` / `page_end` | `PositiveInt \| None`, default `None` | 1-based inclusive page range |
| `line_start` / `line_end` | `PositiveInt \| None`, default `None` | 1-based inclusive line range |
| `chunk_id` | `NonBlank`, required | Original parsed-chunk ID |
| `parser_name` | `NonBlank`, required | Name of the parser used for the locator |
| `parser_version` | `NonBlank`, required | Version of the parser used for the locator |

At least one complete page or line range is required. Endpoints must be supplied together and the end cannot precede the start. Both ranges may be supplied. A locator with only `chunk_id` or free text and no range is invalid. Future B/D adapters verify locators against actual source files. The model does not read files.

### `EvidenceRecord` (B → C/D/E)

| Field | Type / default | Constraint |
|---|---|---|
| `snapshot_id` | `SnapshotId`, required | Declared source snapshot |
| `document_id` | `DocumentId`, required | Declared logical document |
| `version_sha256` | `Sha256`, required | Declared source content version |
| `locator` | `SourceLocator`, required | Structured source locator |
| `excerpt` | `NonBlank`, required | Verbatim source excerpt, without model summaries |
| `retrieved_at` | UTC aware datetime, required | Excluded from evidence identity |
| `advisory_summary` | `str \| None`, default `None` | Advisory only, with no review authority |
| `upstream_context_id` | `str \| None`, default `None` | Opaque upstream debugging reference, excluded from team evidence identity |
| `evidence_id` | `EvidenceId`, optional for automatic generation | Validate explicitly supplied values against the canonical hash |

**There is no `accepted` or `status` field. Without a valid corresponding review decision, treat evidence as pending. Do not infer accepted from model summaries, upstream scores, `Context.id`, or the evidence object itself.** The model does not trim or rewrite `excerpt`. Every change to a source character changes evidence identity.

### `ReviewDecision` (C → D/E)

| Field | Type / requiredness | Constraint |
|---|---|---|
| `evidence_id` | `EvidenceId`, required | Evidence under review |
| `snapshot_id` | `SnapshotId`, required | Snapshot to which the decision applies |
| `question_id` | `QuestionId`, required | Question to which the decision applies |
| `status` | `pending \| accepted \| excluded`, required | ReviewDecision is the only shared model allowed to express review state |
| `actor_kind` | `Literal["human"]`, required | Models or agents cannot declare the decision maker type |
| `reviewer_ref` | `ReviewerRef`, required | Pseudonymous reference. Generates no signature |
| `revision` | `PositiveInt`, required | Declared review ledger revision |
| `reason` | `NonBlank`, required | A reason is required even for pending events |
| `decided_at` | UTC aware datetime, required | Time of decision or reset to pending |

Review authority must come solely from a `ReviewDecision` produced by actual human action in C and stored in a trusted ledger. `actor_kind="human"` is structural and cannot authenticate the operator. C still needs a human/agent boundary, append-only ledger, revision advancement, and digest calculation. **This round implemented none of this functionality and obtained no actual approval.**

### `AnswerDraft` (D → E)

| Field | Type / default | Constraint |
|---|---|---|
| `answer_id` | `AnswerId`, required | Draft or generation run identity |
| `snapshot_id` | `SnapshotId`, required | Snapshot bound to generation |
| `question_id` | `QuestionId`, required | Question bound to generation |
| `review_revision` | `ReviewRevision`, required | Review revision bound to generation. 0 is reserved for abstained/failed |
| `review_digest` | `Sha256`, required | Ledger digest bound to generation. This model checks format only |
| `approved_evidence_ids` | `tuple[EvidenceId, ...]`, required | Declared approved set without duplicates |
| `sent_evidence_ids` | `tuple[EvidenceId, ...]`, required | Declared set actually sent in this run, without duplicates |
| `citation_evidence_ids` | `tuple[EvidenceId, ...]`, required | Declared set of citations in the body, without duplicates |
| `status` | `draft \| abstained \| failed`, required | Direct `released` status is disallowed |
| `body` | `str`, required | See status constraints below |
| `refusal_reason` | `str \| None`, default `None` | Reason for abstention or failure |
| `generated_at` | UTC aware datetime, required | Explicit generation or failure time |

The three ID tuples preserve input order, require unique IDs within each tuple, and always satisfy `citation_evidence_ids ⊆ sent_evidence_ids ⊆ approved_evidence_ids`.

| Status | approved / sent | body | citation | refusal_reason |
|---|---|---|---|---|
| `draft` | Both must be nonempty | Must contain a non-whitespace character | May be empty and must be a subset of sent | Must be `None` |
| `abstained` / `failed` | May be empty, subject to subset constraints | Must be exactly `""` | Must be empty | Must contain a non-whitespace character |

An empty approved set permits only `abstained` or `failed` with an empty body and no citations. A failure may retain previously sent approved IDs for traceability without exposing a scientific answer. Future D runtime logic verifies that no generation call actually occurred. This model imposes data constraints only.

**These sets are declarations without external ledger verification.** This round does not verify the current accepted set or actual outbound content, parse citation markers in `body`, or calculate authoritative `review_digest`. A valid AnswerDraft alone does not qualify for release.

### `ReleaseDecision` (D → E)

| Field | Type / requiredness | Constraint |
|---|---|---|
| `answer_id` / `snapshot_id` / `question_id` | Corresponding IDs, required | Declared bound objects |
| `review_revision` / `review_digest` | `ReviewRevision` / `Sha256`, required | Declared bound review version. 0 is reserved for blocked |
| `status` | `released \| blocked`, required | Recorded form of the release decision |
| `reason_codes` | `tuple[ReasonCode, ...]`, required | Unique machine-readable codes without implicit defaults |
| `snapshot_check_passed` | strict bool, required | Declared snapshot/document version check result |
| `review_check_passed` | strict bool, required | Declared review revision, digest, and scope check result |
| `evidence_check_passed` | strict bool, required | Declared check of actual sent evidence against the approved scope |
| `citation_check_passed` | strict bool, required | Declared citation mapping and provenance check result |
| `answer_check_passed` | strict bool, required | Declared draft structure and state check result |
| `decided_at` | UTC aware datetime, required | Decision time |

For `released`, all five checks must be `True` and `reason_codes` must be empty. For `blocked`, include at least one reason code. Other runtime policies may block release with all structural checks true. Boolean fields reject `1` and `"true"`.

This **result record** cannot act as a release engine. A caller can construct five true fields without proving that checks ran. D must recheck trusted runtime state before constructing the decision. The model cannot substitute for an actual release decision, race prevention, semantic evaluation, or human approval.

## 3. Canonical Hashing Must Match Across Modules

Definition of `canonical_json(x)`

```python
json.dumps(
    x,
    ensure_ascii=False,
    sort_keys=True,
    separators=(",", ":"),
    allow_nan=False,
).encode("utf-8")
```

Then use `hashlib.sha256(...).hexdigest()`. No trailing newline, separator spaces, trimming, case conversion, or Unicode normalization such as NFC/NFKC is applied. This defines project-specific canonical JSON for the fields below and does not claim full RFC 8785 implementation.

### Snapshot Identity

```text
snapshot_id = "snap-" + SHA256(canonical_json({
  "schema_version": 1,
  "documents": [complete DocumentVersion JSON objects in ascending document_id order]
}))
```

Each document has exactly `schema_version`, `document_id`, `version_sha256`, `title`, `source_name`, and `status`. The hash excludes `created_at` and `snapshot_id` itself. Changing a title or display filename changes snapshot identity even when the content SHA stays the same. Document reordering and capture time changes leave identity unchanged. An omitted ID is generated and mismatched explicit IDs are rejected.

### Evidence Identity

```text
evidence_id = "ev-" + SHA256(canonical_json({
  "schema_version": 1,
  "snapshot_id": snapshot_id,
  "document_id": document_id,
  "version_sha256": version_sha256,
  "locator": complete SourceLocator JSON,
  "excerpt": verbatim excerpt
}))
```

The complete locator contains `schema_version`, `page_start`, `page_end`, `line_start`, `line_end`, `chunk_id`, `parser_name`, and `parser_version`. Missing range fields validated as `None` are included in the hash as JSON `null`. Upstream IDs, summaries, and `retrieved_at` **do not participate in identity**. Changes to source snapshot, document, content version, locator/parser, or excerpt invalidate the original evidence ID.

C/D must define and jointly test authoritative ledger assembly, ordering, revisions, and verification for `review_digest` during formal implementation. The model only enforces 64-hex format and explicit binding. It does not preimplement the ledger. A synthetic fixture digest hashes explicitly synthetic structure and confers no runtime recognition or signature.

## 4. Boundary Between Structural Validation and Functional Authority

| Implemented in models this round | Requires student module implementation and cannot be established by the contract alone |
|---|---|
| Validate versions, IDs, times, locators, duplicates, states, and subset shape | A verifies actual file-byte hashes and ready-state provenance, persists snapshots, and prevents historical overwrites |
| Derive and validate snapshot ID from canonical document metadata | B/D verify snapshot membership, match locators and excerpts to source files, and ensure parser reproducibility |
| Derive and validate evidence ID from source text and locator | C authenticates actual human actions, appends review events, advances revisions monotonically, and produces trusted digests |
| Evidence cannot carry accepted state and review actors must be human | D reads the approved set from a trusted ledger and uses only that set in outbound content |
| An empty approved set permits only abstention/failure with an empty body | D makes zero model calls without approved evidence and blocks release if corpus or review changes during generation |
| Declared citations must fall within declared sent/approved scope | D parses actual citations, maps versions, and verifies the external ledger and freshness |
| A released declaration requires five true checks and no reason codes | D determines release and enforces semantic thresholds. E displays, exports, and saves history only according to trusted decisions |

These cross-object and external-state checks **were not implemented in this round**. A valid object or consistent citations in a synthetic scenario do not establish that runtime authorization passed.

## 5. Examples, Schemas, and Execution

- `test/fixtures/contracts/` contains seven hand-written wrappers marked `synthetic: true` and one original TXT file. Only wrapper `data` is contract input. Metadata must not enter the closed models. There are no actual papers, paid model replies, human signatures, or approvals.
- The seven `*.schema.json` files are generated by actual `model_json_schema()` and checked for drift. `uniqueItems` is exposed explicitly. Canonical hash equality, locator range relationships, state conditions, and cross-field subsets depend on Pydantic validators and cannot all be established by ordinary JSON Schema validation.
- Tests cover JSON round trips and Unicode for all seven classes, with negative tests for each of the five main classes. Cases include wrong versions, extra fields, duplicate identities, hash mismatches, invalid SHAs, missing locators, reversed ranges, forged actors, empty approved sets, out-of-scope citations, unauthorized states, inappropriate releases, naive timestamps, and revalidation of constructed instances.
- Tests import only the team shared interface. They do not import PaperQA, access the network, read credentials, or call models.

The independent verification command explicitly avoids upstream pytest configuration.

```sh
PYTHONPATH=src .venv/bin/python -m pytest -c /dev/null --disable-socket test/offline/test_contracts.py
```

Actual per-case RED→GREEN output and subsequent regression/static checks are in `artifacts/verification/contracts-tdd.txt`. This records engineering execution and does not constitute human pre-implementation test approval or a student OpenCode transcript.
