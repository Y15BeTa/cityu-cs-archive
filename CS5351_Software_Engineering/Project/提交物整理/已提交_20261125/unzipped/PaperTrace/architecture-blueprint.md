# PaperTrace Architecture Blueprint (Sole Authoritative Text)

> Historical architecture proposal. First-round design assumptions and verification targets are retained. See [Report.md](Report.md) for repository PR evidence and the evaluation record.
> Pinned upstream: `Future-House/paper-qa@c692d0dfeac4a0296599f7fe21a253a58b7ac12a`. Existing `frozen_check` protects the pinned tag/commit for ordinary feature PRs. Preserve upstream source, tests, and locks. Necessary compatibility fixes require a separate ADR and human PR, explicit updates to the fitness rule and comparison criteria, and affected regressions. Verbal approval alone cannot make current CI pass. No bypass authorization platform.
> The initialization round covered documentation, shared contracts, and tooling. By 2026-11-25, Modules A–E had merged to `main`, the team had completed its supervised OpenCode approval loop, and branch protection was active. Live collection was complete, with independent blind evaluation on PR #85 and the upgrade to five of six required checks still pending.

## 1. What This Document Governs

PaperTrace is an **Evidence Review Workbench**. Import papers → retrieve candidate evidence → have a human accept or exclude it → generate an answer solely from approved evidence → save a traceable report. The topic and five feature responsibilities are set. Architecture, safety tests, and each execution plan still require human review. Topic selection confers no implementation approval.

Order of precedence for architectural constraints: original course brief and explicit authorization → reviewed requirements/invariants → blueprint and ADRs → shared data contracts → approved plan and tests → module code. Stop in planning on conflicts and report differences. Models cannot choose the more permissive interpretation. Editing a document cannot enact unapproved changes.

The original startup process draft was `TEAM_START_HERE.md`. The delivery package opens at the [root README](README.md). The staged startup instructions are in [`AGENTS.md`](AGENTS.md) and [`Prompt.md`](Prompt.md). Before module Plan, read only root `AGENTS.md` / `Prompt.md`, your module brief, relevant registry and `contracts.py`, and relevant integration contract sections. Consult other architecture material as needed, without requiring a repository-wide read or an unbounded reading sequence. This blueprint is an in-depth design reference. Key decisions include [ADR-001](docs/architecture/adr/001-architecture.md) and proposed [ADR-002](docs/architecture/adr/002-development-readiness.md).

Page 5 of the project brief places the single-file architecture deliverable in the architecture directory. The page 9 tree also lists a root blueprint. The root file is canonical and `docs/architecture/architecture-blueprint.md` is a pointer to prevent divergence. Students must confirm submission layout with the instructor. [1]

## 2. Drivers, Scope, and Exclusions

| Architecture driver | Design response | Limits of commitment |
|---|---|---|
| Real AI with deterministic safety boundaries | Reuse PaperQA2 retrieval, summarization, and answers. Human review and D release gate hold decision authority | Initialization contract tests supply no live AI evaluation |
| Five people each contribute a whole feature | A–E each own requirements, design, supervised development, positive/negative tests, and PRs. Integrate by interface | No member limited to documentation or CI |
| Maintainable for beginners with low coupling | Python 3.14, five modules, thin Streamlit, local file state, sole PaperQA2 adapter boundary | No separate frontend/backend, large database, or microservices |
| Human review cannot be replaced by a model | Append-only `ReviewDecision` ledger is sole source of approved evidence. D checks freshness and the three-set relation | Relevance, fluency, and self-reported success confer no review |
| Auditable state | Immutable sources, snapshots, evidence, and reports. New versions get new identity | SHA256 supplies neither a tamper-proof signature nor scientific validation |
| Cost and privacy | Disable all models by default. Every authorized outbound path budgets, calls, then reconciles | Upstream `session.cost=0` establishes neither zero requests nor zero cost |

Page 3 of the project brief requires a real AI component and deterministic code to constrain AI outputs. Pages 5–6 and 10 require architecture, negative tests, three verification layers, and gates. Page 25 of the course introduction advocates low coupling, clear responsibility, and low token use. It supplies no measured improvement for this product. [1][2]

**MVP usage boundary.** Single machine, user, and writer. Streamlit listens only on local loopback, with no public deployment or multi-user access. Import authorized local PDF/TXT. Prefer explicitly pinned PDF text parsing and report scans or location errors as failures. No silent fallback to paid OCR. Verify permission per original. Originals stay out of Git by default.

**MVP exclusions.** Third-party, downloaded, or shared pickle indexes, targeted physical vector deletion, cross-store transactions, cloud collaboration, automatic web-wide paper discovery, automatic adjudication of scientific facts, multimodal enrichment, and autonomous tool loops. Removing a paper changes the new snapshot. Historical versions remain traceable. No physical vector erasure is claimed.

## 3. System Boundaries and Five Modules

```mermaid
flowchart TB
    U[Local user] --> UI[Thin Streamlit interface\nDoes not own authorization state]
    UI --> A[A library\nOriginals, versions, snapshots]
    A -->|CorpusSnapshot + managed originals| B[B retrieval\nSole PaperQA2 adapter boundary]
    B -->|EvidenceRecord candidates| C[C review\nAppend-only human decision ledger]
    U -->|Explicit accept or exclude| C
    C -->|Current snapshot, revision, digest, approved set| D[D answer\nAssembly constraints, release gate]
    D -->|Approved evidence and call permission| B
    B -->|Controlled fresh PQASession| PQ[Frozen PaperQA2]
    PQ --> B
    B -->|Draft and actual call records only| D
    D -->|AnswerDraft + ReleaseDecision| E[E reports\nRead-only history, exports]
    E --> UI
    B --> G[Controlled model factory and call gateway\nDefault deny, budget, deadline, HTTP metering]
    G -. Outbound only after separate approval .-> M[Explicitly approved provider/model]
    A --> S[Private local project state\nExcluded from Git commits]
    C --> S
    E --> S
```

The gateway is **internal B infrastructure**. D's call plan owns budget rules and B executes outbound calls. A ingestion representations, B retrieval/summaries, and D answers all use this boundary. The diagram grants no permission for preprocessing models to bypass it.

| Element / target path | Responsibility and writable state | Input → output | Prohibited |
|---|---|---|---|
| A `src/papertrace/library/` | Import state, managed originals, logical ID, SHA256 version, immutable snapshot, current pointer | Local files → `CorpusSnapshot` | Deciding evidence acceptance or directly importing `paperqa` |
| B `src/papertrace/retrieval/` | Parsing, retrieval, model adaptation, rebuildable representation cache, call accounting | Snapshot/question → `EvidenceRecord`. Approved evidence/permission → raw answer draft | Writing review ledger, deciding release, granting model file or tool access |
| C `src/papertrace/review/` | Distinguish originals from summaries, compare, accept/exclude, append `ReviewDecision` | Evidence + explicit human action → current review projection | Prefilling accepted from models, summaries, or imported files |
| D `src/papertrace/answer/` | Select approved set, budget context, answer state, verify citations and freshness | Snapshot + review projection + question → `AnswerDraft` / `ReleaseDecision` | Direct `paperqa` imports, supplemental retrieval after abstaining, changes to human review |
| E `src/papertrace/reports/` | Immutable research records, history view, authorized exports | D decision and evidence package → local report | Presenting draft/stale as released or overwriting reports |
| Shared `contracts.py` | Sole frozen data definitions, no business logic or external calls | Five standard objects | Duplicate module-private contracts of the same name |
| Thin UI candidate `src/papertrace/app.py` | Sequential calls, form validation, and state display with single-writer coordination as a design requirement | User actions → module commands | Treating `session_state` as persistent authorization ledger or caching reusable PQASession across turns |

These are **target paths and responsibilities**. Directory implementation status requires separate evidence. Import directions are UI → A/B/C/D/E, modules → contracts, D → B public controlled interface, B → paperqa. E consumes standard data only and performs no model calls. Read across modules through interfaces. Direct writes to another module's files are prohibited. Structural tests verify that only B imports `paperqa` and importing pure contracts initializes neither upstream nor models.

## 4. Integrating Pinned Source and Existing Capabilities

Line numbers refer to the pinned commit. Audit drafts and releases have separate numbering. The audit package provided analytical input and no runtime receipt. [12]

| Baseline fact | Exact source | PaperTrace addition and limit |
|---|---|---|
| `Docs.aadd` computes MD5. Missing citation can call model, and doc details can call model and metadata service | `src/paperqa/docs.py:171–206,224–311` [3] | A uses SHA256 versioning. B requires human/manifest citation and disables doc details, media, and enrichment. A cannot call the default quickstart directly |
| `aadd_texts` / `retrieve_texts` may trigger embedding. Deferral still allows later outbound calls | `docs.py:340–386,437–489` [3] | Ingestion and retrieval embedding both require approval and metering as well as answering |
| `aget_evidence` can return summary, score, and original Text, with local retries | `docs.py:492–585`, `core.py:233–269,305–378,383–400` [3][6] | B retains original and locator. Summary and score are advisory. Internal retries need budget |
| `Context.id` defaults to question and first 500 summary characters, omitting source version | `types.py:238–316` [4] | Derive team evidence ID from immutable sources. Model extras confer no identity or authorization |
| `aquery` constructs model first. Empty contexts can trigger default retrieval. Pre/post can make more calls | `docs.py:602–639,694–711` [3] | D checks empty approved set before B. B injects controlled objects with `get_evidence_if_no_contexts=false`, `pre=None`, `post=None` |
| Default serializer applies top-N/cutoff and joins summaries, without hard token cap | `settings.py:1179–1250` [5] | D/B use deterministic custom assembly and record actual sent. Session membership alone does not establish transmission |
| Unknown citations in `raw_answer` may disappear in formatting | `types.py:474–526` [4] | D validates raw output before cleanup. Removing bad citations cannot yield a pass. Use structural parsing beyond `used_contexts` substring checks |
| Vector deletion has tombstone mitigation, and old session evidence has no automatic snapshot check | `docs.py:403–435,476–490,609–647` [3] | New snapshot, new session, freshness gate. MVP does not resolve full vector lifecycle |
| `SearchIndex` documents and `files.zip` mapping both have pickle loaders | `agents/search.py:86–93,242–257` [7] | Reject third-party indexes and avoid high-level directory index imports. JSON documents still leave mapping risk |
| High-level Agent constructs index first and can answer outside timeout. Reset can clear Docs | `agents/main.py:121–124,155–183`, `agents/env.py:243–272` [8][13] | Disable autonomous Agent and fake-agent entry points. Fixed-order low-level async APIs provide more control |

Upstream already supplies retrieval, summaries, citations, some empty-evidence abstention, retries, and token statistics. The team adds human authorization, source identity, controlled outbound calls, and release/history contracts. Renaming existing capabilities confers no originality.

## 5. Five Shared Contracts and Identity Rules

`src/papertrace/contracts.py` defines authoritative fields, enums, and JSON schema. The table describes semantics and cannot replace implementation or expand fields without authorization. All objects are **frozen**, including immutable collections and nested objects. State changes create new objects or append events.

| Contract | Required semantics |
|---|---|
| `CorpusSnapshot` | Immutable document inventory. `snapshot_id` hashes the normalized sorted inventory. Timestamps and random session IDs do not define identity. Logical ID identifies the paper, SHA256 version the exact bytes |
| `EvidenceRecord` | Snapshot, doc, version, locator, and original text. ID derives from hash of those inputs. Separate advisory summary and score. **No standalone accepted field** |
| `ReviewDecision` | Created only by explicit human action and appended to C ledger. Latest valid decision for snapshot/evidence forms projection. Default `pending` |
| `AnswerDraft` | Binds question, current turn snapshot, review revision/digest, approved/sent/cited sets, and raw draft/status. Conveys no release authority |
| `ReleaseDecision` | D's deterministic decision may abstain, block, mark stale, or allow release. Model `approved: true` and scientific certification remain outside its meaning |

Current AnswerDraft statuses are draft/abstained/failed. ReleaseDecision has only released/blocked. “Stale” denotes a blocked reason/UI state and adds no contract enum.

Use contract-defined canonical serialization for identity, including encoding, field and collection ordering, and schema/domain version. Avoid ambiguous string concatenation. Doc version is SHA256 of source bytes. Parser/chunker/embedding/prompt versions belong to a separate representation fingerprint and cannot substitute for source-byte identity. Locator gives verifiable page or line ranges and chunk number. Show only the precision available and never invent character offsets or exact bbox. PDF chunks already have page ranges at `readers.py:92–143`. [9]

Current SourceLocator accepts only complete page or line ranges and chunk/parser identifiers. Character offsets/bbox are future contract extensions. Project ReviewDecision by `(snapshot_id, question_id, evidence_id)`. Acceptance cannot transfer between questions.

For the same original, summary changes leave source identity unchanged. Changes to original byte version, locator, or snapshot require new evidence ID derivation. IDs asserted in summaries, upstream `Context.id`, model accepted claims, and cached approval labels have no authority over C's ledger.

## 6. Normal Sequence and Three Hard Gates

1. **A ingestion gate.** Check path/type/size/license → copy into managed area → validate SHA256 → set explicit parse success/failure → create new snapshot and atomically switch pointer. A partly failed batch remains incomplete. Preserve external originals.
2. **B candidate retrieval.** Pin snapshot and representation fingerprint. Require permission for embedding/summaries. Return originals, resolvable locators, and advisory summaries to C. Without permission show “Model authorization pending” and return no fabricated results.
3. **C human review gate.** UI shows fixed original text, source version, and summary advisory. Explicit accept/exclude appends a decision. Each effective change increments `review_revision` and recomputes `review_digest`. Refresh never replays approval.
4. **D pre-generation gate.** Read current snapshot and C projection. With no current accepted evidence, directly `abstain` with **zero model factory initializations, SDK calls, and HTTP attempts**. Skip B generation and prevent supplemental retrieval.
5. Assemble context only with approved evidence and record approved. Budget trimming produces sent, ensuring `sent ⊆ approved`. Put only sent approved originals or their clearly labeled summaries in **fresh** `PQASession.contexts`. Exclude prior sessions and pending/rejected evidence. B maps short upstream aliases one-to-one per turn. D verifies full evidence IDs. Aliases confer no authority.
6. B explicitly disables auto-retrieval, pre/post, metadata/enrichment, and high-level Agent. Initialize controlled factories only after approval and budget checks. Before answering, record actual final payload tokens, sent IDs, request ID, call permission, and deadline. Record every outbound attempt.
7. **D release gate.** Check raw format and citations → `cited ⊆ sent ⊆ approved`. Validate source locator/version → reread current snapshot and review revision/digest. Any change yields `stale` and prevents release. A successful non-abstaining answer requires traceable citations. Semantic support requires human assessment or evaluation.
8. E persists decision and evidence package in matching status. Keep release verification and E write in the same single-writer critical section. Recheck freshness just before writing to prevent bypass between verification and persistence. Release the lock during generation so A/C can finish changes. Invalidate results from outdated state.
9. Released history always shows the snapshot/review version at the time. Current snapshot changes may append superseded annotations or derived views, preserving old reports. Historical export grants no new release. New current reports pass D again.

`approved` is the full current accepted set derived from C at generation start. `sent` is the subset actually in the final payload. `cited` is the set from parsing structured raw citations. Revoking and then accepting again changes revision and blocks the old result even if membership matches. Never recover authorization sets from summaries, self-reports, or UI cache.

## 7. Context and Call Budgets

See [memory-design.md](docs/architecture/memory-design.md) for the algorithm. The design defaults are an input hard cap of **12,000 tokens**, compaction/trimming from **9,000**, and output at most **2,000**. PR #87 applies the input cap to deterministic pre-dispatch estimates and records actual provider usage separately. Count actual system/user/template/tool framing for every call. Input plus output reserve must fit approved window. Scores/counts cannot substitute for token budgeting.

Layer order is identity → standing constraints → authorization summary → source material → history → recovery state → current question. Trusted code derives authorization from ledger. An LLM cannot summarize fixed identity, limits, or authorization IDs into new identities or decisions. Deduplicate → prioritize → count → deterministic compaction → reinject critical constraints → assemble → count final tokens. Refuse if still too large.

Disable citation inference, metadata HTTP, media enrichment, pre/post, and autonomous Agents by default. Embedding, candidate summaries, answers, and each retry require explicit provider/model, data scope, spending, and count approval. Count factory initialization, SDK attempts, HTTP attempts, successful responses, usage, and cost separately. Missing usage is unknown, never 0. Upstream `PQASession.add_tokens:414–433` is retrospective and cannot implement this contract alone. [4]

## 8. State, Permissions, Monitoring, and Failure Actions

A snapshots, C append-only review ledger, and E reports are authoritative. Streamlit session_state and pickle confer no authority. Exclude private runtime directories from Git and partition originals, evidence, logs, and exports. See the state design for paths, privacy, retention, and recovery.

Use default deny for non-allowlisted code, data, networks, and tools. Development AI and product user authorization are separate. Coding access to a module confers no right to create `ReviewDecision`, read real papers, or run models. See the permission table.

Allowlisted events include at least `request_id`, snapshot, review revision/digest, policy/prompt/model/representation IDs, approved/sent/cited counts and required IDs, decision, reason, tokens, and attempt counts. Normal logs omit keys, full paths, source text, full questions, and private reasoning. Keep originals only in controlled evidence storage. Pause release and quarantine records on authority/provenance issues. Abstain on empty approval. Stop new outbound calls on budget exhaustion or timeout. Isolate corrupt storage read-only and avoid automatic repair that masks failures. See invariant register for concrete fallbacks.

These events and monitoring rules are design contracts. The merged modules implement the core authorization and release boundaries. Deployment and runtime monitoring claims require observed evidence.

## 9. Verification and Course Gates

- **Structural.** Frozen contracts, round trips, invalid inputs, B-only upstream imports, no premature implementation, unchanged baseline, default-deny paths, all call sites in matrix, and one authoritative blueprint.
- **Regression.** Preserve upstream `tests/` and separate `test/offline/` from `test/live/`. Run all registered prior suites each round. Identify skipped/xfail/missing dependencies explicitly. A green offline subset does not represent full regression.
- **Behavioral.** Fixed cases for abstention, citations, stale status, and reinjection. Fake models verify deterministic gates. Real retrieval/answer quality requires an approved provider/model and fixed evaluation set, with actual receipts. Stubs and old cassettes cannot substitute.
- Every feature needs at least one negative test and every INV a test that fails when deliberately broken. Planned matrix IDs establish neither implementation nor passing results. Page 6 requires three verification layers. Page 10 requires six blocking gate classes and ADR plus human review for safety paths. [1]

| Six gate classes | Architecture requirement | Claims initialization cannot establish |
|---|---|---|
| Prior test approval | Bind requirements, test-content hash, pre-implementation version, and trusted human review | Agent-authored approval is insufficient |
| Static/dependency/security/permission | Per-commit lint/type/dependency. Safety PRs add contract/security/API/permission checks | Local documentation or CI file does not prove remote enforcement |
| Schema | Registry validates with complete IDs, fit criteria, and traceability | Schema pass gives no product compliance claim |
| Semantic | Prompt/model changes require fixed live evaluation and thresholds | Missing approval or execution blocks. No skip-as-pass |
| Regression | Full prior suite inventory and actual results | Live cost does not waive course requirements |
| AI-use log | Link every code/prompt change to actual tool contribution and human intervention | Never fabricate sessions, approvals, or member contributions |

Configure and read back all required checks, administrator bypass, and branch protections in the actual public team repository, then test with a failing PR before claiming enforcement. As of 2026-11-25, `main` branch protection requires four checks. The fifth awaits the PR #85 blind-evaluation merge. See [Report.md](Report.md).

## 10. Workflow and Change Policy

Classify requirements → compare alternatives/ADR → design interfaces and negative tests → **student approves tests and execution plan** → OpenCode build → structural/regression/behavioral verification → independent PR review → human merge. Preserve failure receipts first and update bug/debt and requirements/architecture/tests. Never lower thresholds, change fixture answers, or delete rejection paths to pass.

Safety changes involving review authority, source identity, release gate, budget, permission, pickle, or history need a new or revised ADR, impact inventory, negative tests, and actual student approval. Ordinary details also respect module boundaries. After requirement changes, synchronize governance within one sprint (page 6). Update requirements, contracts, architecture, prompt, tests, trace, and AI-use log together. [1]

A–E feature ownership remains stable. **Process roles rotate**, including planning lead, test design reviewer, verification supervisor, PR reviewer, and integration lead. This preserves one feature assignment and the page 4 rotation requirement. No permanent management position or personal identities in this document. [1]

## 11. Matters for Student Confirmation

- 12,000/9,000/2,000 engineering defaults are implemented locally. Formal review and remote adoption require corresponding evidence.
- Course introduction pages 5 and 20 designate **OpenCode** as coding agent, and page 20 emphasizes genuine supervision. The initial setup was outside formal OpenCode D5 records and cannot be relabeled. Page 6's evaluation model description grants no model-call approval. [2]
- Page 2 of the brief says “five annotated transcripts,” while page 6 D5 says “one full, raw transcript / from scratch.” Students must confirm interpretation and PaperQA2 reuse boundaries with the instructor. [1]
- Page 7 of the introduction only says **Week 13 Project Due**. Verify exact date and time zone in current notices. Page 23 also requires a 10-minute demo and excludes video and API keys from ZIP. [2]
- The historical initialization materials omitted names, student IDs, and accounts. The delivery report records team identities, contributions, and reflections. Final D6 on pages 6–7 requires actual identities, relative contributions, and individual reflections, with formatting requirements including at most 10,000 words and more than 15 pages, 12pt single-spaced. Course formatting and acceptance remain subject to instructor confirmation. Anonymous initialization cannot stand in for D6. [1]
- Review paper and optional parser licenses individually. The main package declares Apache, and PyMuPDF subpackage declares AGPL. Root license does not extend to every dependency or paper. [10][11]

## Sources

[1] urn:sha256:6af742d3cbc0973b056a084ba54ff413a5885b1bb4d6a97b0b08b93f64f2ef7e — CS5351-2026-2027-project.pdf (local verbatim extraction, 10 pages)
[2] urn:sha256:16d399f7ca14e0c49dea382cec3893bbee8f589edcaee5131f10fad257d3acb5 — cs5351-2026-2027-introduction.pdf (local verbatim extraction, 27 pages)
[3] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/docs.py — Pinned baseline src/paperqa/docs.py
[4] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/types.py — Pinned baseline src/paperqa/types.py
[5] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/settings.py — Pinned baseline src/paperqa/settings.py
[6] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/core.py — Pinned baseline src/paperqa/core.py
[7] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/search.py — Pinned baseline src/paperqa/agents/search.py
[8] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/main.py — Pinned baseline src/paperqa/agents/main.py
[9] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/readers.py — Pinned baseline src/paperqa/readers.py
[10] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/pyproject.toml — Pinned baseline pyproject.toml
[11] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/packages/paper-qa-pymupdf/pyproject.toml — Pinned baseline PyMuPDF subpackage license declaration
[12] urn:sha256:21f1c516a57e975a284d1d278926fedd9755a6d0036314279663c4074063942a — PaperQA2 audit handoff ZIP (read extracted Markdown only)
[13] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/env.py — Pinned baseline src/paperqa/agents/env.py
