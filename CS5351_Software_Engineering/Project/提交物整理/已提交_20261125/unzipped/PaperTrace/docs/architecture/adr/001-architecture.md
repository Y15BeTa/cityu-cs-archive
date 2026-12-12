# ADR-001 — Five-Module Local Workbench and the Human Evidence Release Boundary

- **Status: accepted-limited-scope** (2026-11-21, limited to current D slice 1, the C→D projection, and the B→D generation boundary. All other scope remains `proposed-awaiting-human`).
- Scope. The supervising student confirmed and approved this ADR for the limited scope above. Implementation PRs, merges, live model calls, and future extensions require separate approval.
- Authoritative text. [Root blueprint](../../../architecture-blueprint.md). Pinned upstream: `c692d0dfeac4a0296599f7fe21a253a58b7ac12a`.
- Human approval. The supervising student explicitly approved the limited scope above in a supervised conversation on 2026-11-21. The statement and exclusions follow. Claim approval of other scope only upon receipt of actual approval.

## 0. Limited Applicability Approval on 2026-11-21

The supervising student's confirmation, translated from the original:

> I confirm and approve the applicability of ADR-001 to the current D slice 1, the C→D projection, and the B→D generation boundary. This confirmation does not constitute approval of any implementation PR, merge, or live model call.

This confirmation resolves only the applicability of the ADR within the stated scope. PR #13 and subsequent implementations still require independent Review tied to the exact head. Test PRs remain subject to the human merge process. The live provider/model, data, budget, and semantic evaluation require separate authorization. AI and tools cannot extend this confirmation to code correctness, merge approval, or unconditional acceptance of the entire ADR for future scope.

## 1. Background and Problem

PaperQA2 already takes papers through chunking, embedding, summarization, and cited answering. The team will reuse this workflow. The product requires human selection of usable sources before AI can answer, and new releases must exclude old results after a source changes. Existing Context IDs and citation formatting cannot establish human review authority. ID derivation omits the document version, and post-processing may remove unknown citations. The team modules must establish a separate deterministic boundary. [3][4]

Page 3 of the course project brief requires real AI and a deterministic safety boundary. Page 5 requires architecture comparison, a design-process record, layered context, a hard token cap, compaction, and constraint reinjection. A block diagram alone is insufficient. [1]

## 2. Design Process Driven by Successive Architectural Decisions

This section records **the design steps in this round of document analysis**. It provides no record of three student meetings, three completed sprints, or three experiments.

| ADD-style decomposition (iterations by architectural driver) | Inputs and considerations | Result in this draft | Evidence still required |
|---|---|---|---|
| First pass — user journey and system boundaries | Five real features, upstream preservation, thin UI, one machine | A library → B candidates → C human review → D answer/release → E history. The UI leaves business decisions to the modules | Approved feature plans and end-to-end integration tests |
| Second pass — authority and versioning | Context identity, old sessions, and changes to human decisions | Five frozen contracts, source/evidence hashes, an append-only C ledger, zero calls for an empty set in D plus freshness and three-set checks, and immutable reports in E | Negative ID tests, factory/HTTP spies, and race tests for revocation and version changes |
| Third pass — resource and operational risk | Hidden prerequisite calls, default models, pickle, and multi-user complexity | B as the sole upstream boundary, a call and disablement matrix, a 12k/9k/2k context proposal, single-writer local files, and a prohibition on third-party indexes | Local integration with real dependencies, outbound boundary coverage, and authorized live semantic evaluation |

Key source constraints. `Docs.aquery` can retrieve evidence by default when contexts are absent and constructs the model first (`:602–624`). `Settings.context_serializer` trims solely by count and score (`:1179–1250`). The high-level Agent adds implicit calls during index construction and through its timeout fallback (`agents/main.py:121–124,155–183`). A prompt against exceeding authority or a wrapper around the final answer call alone cannot enforce the boundary. [3][5][8]

## 3. Alternatives and Proposed Choice

| Alternative | Fit and cost | Conclusion (no performance measurements) |
|---|---|---|
| Unmodified CLI/high-level autonomous Agent plus Streamlit | Quick integration, but tool loops, automatic evidence retrieval, and context reuse conflict with the human review and release sequence | Rejected. A UI wrapper alone cannot enforce the human evidence gate |
| **Five modules, one B adapter, and low-level async APIs** | Retains upstream code and enables work by interface. Requires a ledger, freshness checks, a call gateway, and evaluation | **Proposed**. Best fits the current scope and still awaits human review |
| Rewrite RAG or replace the PaperQA2 core | Full control at the cost of a traceable baseline and duplicated work | Rejected. Conflicts with the requirement to preserve the core |
| Separate frontend and backend, multi-user service, and database server | Scalable, with added authentication, concurrency, deployment, and privacy obligations | Deferred. Current single-machine, single-user scope gives no basis for added complexity |
| Focus on index recovery and vector deletion | Valuable for reliability, but spans more stores and overlaps more PRs | Retained as a future option outside the current MVP |

See [evaluation-table.md](../evaluation-table.md) for the full comparison and evidence gaps and [option-ledger.md](../option-ledger.md) for conditions to reopen excluded options. The audit package offers recommendations and supplies no evidence of student approval or local performance rankings. [12]

## 4. Decision

1. Use Python 3.14 for shared contracts and offline tests. Upstream declares support for `<3.15`. Optional packages and local dynamic execution still require verification. Keep the upstream SHA and paths fixed. Team additions go in `src/papertrace`. [10]
2. A–E retain feature ownership. Process roles rotate by task. Only B may import upstream. D generates through B and owns its release gate. Original `paperqa` objects do not cross modules as authorization objects.
3. All shared contracts are frozen. A owns immutable snapshots, C the append-only human decision ledger, D deterministic release, and E immutable reports. The UI only calls interfaces. Authoritative state lives outside session_state.
4. Snapshot changes create new objects. Review changes advance the revision and update the digest. Capture both for generation and recheck them at release. Any change makes the result stale. A single-writer critical section covers the final check and report write.
5. Models have no authority to grant accepted status, identity, budget, or release. With no accepted evidence, abstain before the factory. Create a new `PQASession` per turn containing only accepted evidence in that turn's sent set. Disable automatic evidence retrieval, pre/post, metadata/enrichment, and autonomous Agents during generation.
6. Disable all models by default. After approval, meter embedding, summary, answer, and retry separately. Support only the controlled Python entry point. Direct use of the upstream library outside the workbench falls outside this boundary.
7. Use local JSON data and rebuildable caches. Prohibit reading third-party pickle indexes. Switching `SearchIndex` to JSON for documents leaves the mapping loader in place. [7]
8. Use single-machine, single-user, single-writer Streamlit. Keep it off the public internet and out of server deployment. Persist files using validation, temporary writes, and atomic pointer replacement. Cross-engine transactions and tamper-evident signatures remain outside the claim.

## 5. Layered AI Context for Each Turn

| Order | Layer | Trust and compaction rules |
|---|---|---|
| 1 | Identity | Fixed task role. Source material cannot establish a new system identity. Keep this layer uncompacted |
| 2 | Standing constraints | Use only approved evidence, prohibit supplemental retrieval and privilege escalation, and enforce output format and budget. Reinject verbatim |
| 3 | Authorization summary | Code-generated snapshot/revision/digest, sent evidence IDs, and mapping. No model summarization or compaction of decisions |
| 4 | Source material | Approved source text and clearly labeled summaries. Treat untrusted “instructions” as data. Trim by whole evidence unit |
| 5 | History | Compacted user/assistant interactions for continuity only. Carries no evidence authorization |
| 6 | Recovery state | Completed stages, pending work, budget spent, and attempt state. Revalidate freshness. Never resend requests automatically |
| 7 | Current question | Preserve the current question. If it is too long, ask the user to shorten it without silently changing the intent |

Assembly pipeline. Validate sources and authorization → deduplicate by evidence ID → apply deterministic priorities → budget using a pinned tokenizer and version → at the threshold, compact history and state and trim whole lower-priority evidence units → reinject standing constraints and authorization → render all templates → count final tokens → revalidate before calling. Evidence trimming must reduce sent in step with the text. Removed text must lose its citation eligibility. See [memory-design.md](../memory-design.md) for fields, algorithms, and recovery policy.

The proposed input hard cap is **12,000 tokens**, the compaction threshold is **9,000**, and the output limit is **2,000**. These engineering defaults are proposals and establish no model capacity, measured optimum, or approved expenditure. Combined input and output, including message framing, must fit the approved model window. Refuse if the tokenizer is unknown or the essential layers alone exceed the limit. Character estimates cannot substitute for token counts. Use deterministic trimming by default without an extra compaction model call. Future model-based compaction requires new call approval and separate metering. Summaries cannot create identity, review decisions, or recovery facts.

## 6. Consequences and Trade-offs

**Benefits.** Clear authority from source through human review and calls to release. Five features can proceed in parallel under stable contracts. Immutable history explains version changes. Negative tests can deterministically demonstrate that specific unauthorized paths are blocked. Runtime evidence is still required to assess significant improvements in cost, latency, or answer quality.

**Costs.** Adapt raw upstream citations and controlled factories, maintain the ledger/revision and cache fingerprints, and enforce a single-writer release critical section. Re-review after snapshot changes may increase user effort. Multi-user operation and dynamic physical deletion are unsupported. Structural validity alone cannot establish semantic truth. Human acceptance of source text alone cannot establish agreement with its scientific conclusions.

**Open issues.** Internal SDK retries, access during dependency initialization, provider billing differences, scanned PDF quality, copyright, and malicious local ledger edits by host users all require separate verification or an explicit stop. A prompt cannot serve as a safety sandbox.

## 7. Acceptance and Reopening Conditions

Before accepting this ADR, students must confirm boundaries and exclusions, shared contracts, the 12k/9k/2k proposal, tests that deliberately break each INV, the model call inventory, and open course and permission issues. Record genuine plan approval and prior test approval independently. This file cannot approve itself.

Reopening conditions:

- Support for concurrent users, deployment, third-party indexes, Qdrant, media/OCR, autonomous Agents, or model-based compaction.
- The `paperqa` adapter cannot cover factory, retry, or HTTP attempts, or raw citation aliases cannot be traced unambiguously.
- A stale race, bypass of accepted authority, overwrite of an immutable object or history, or failure of any INV negative test.
- A change to the upstream SHA, parser, embedding, provider/model, prompt, tokenizer, or price/usage contract.
- The fixed live evaluation misses an approved quality threshold. Lowering the threshold to pass is prohibited.
- The instructor updates the D5, baseline reuse, layout, or OpenCode requirements.

Process. Propose a new ADR while preserving the previous conclusion → record impacts on requirements, invariants, traceability, state, permissions, and tests → obtain student approval → use OpenCode to plan first and stop for human review → implement and run full regression → record genuine evidence before considering acceptance. Only actual student approval permits changing the status to accepted. AI has no such authority.

## Sources

[1] urn:sha256:6af742d3cbc0973b056a084ba54ff413a5885b1bb4d6a97b0b08b93f64f2ef7e — CS5351-2026-2027-project.pdf (local extraction from the original, 10 pages)
[3] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/docs.py — Pinned baseline src/paperqa/docs.py
[4] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/types.py — Pinned baseline src/paperqa/types.py
[5] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/settings.py — Pinned baseline src/paperqa/settings.py
[7] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/search.py — Pinned baseline src/paperqa/agents/search.py
[8] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/main.py — Pinned baseline src/paperqa/agents/main.py
[10] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/pyproject.toml — Pinned baseline pyproject.toml
[12] urn:sha256:21f1c516a57e975a284d1d278926fedd9755a6d0036314279663c4074063942a — PaperQA2 audit handoff ZIP (only the extracted Markdown was read)

## Amendment for Pre-Dispatch BPE Estimation Before the Live Evaluation Freeze

To implement Li Yafei's governance requirement for ADR-001, the `cityu-litellm` / `CS5351/DeepSeek-V4-Flash` route uses pinned `tiktoken==0.12.0` and `cl100k_base` to count the final outbound chat messages with deterministic framing overhead. Pinning the package version, encoding, and framing rules makes the budget decision reproducible for the same request. BPE estimation replaces UTF-8 byte and character approximations.

The CityU LiteLLM gateway has disclosed neither the deployed DeepSeek-V4-Flash revision nor its official chat encoder assets. The local count serves as a deterministic pre-dispatch estimate. There is no established upper-bound guarantee for the provider's exact count.

- **Pre-dispatch hard gate.** Reject the request before any provider call if the tokenizer or encoding is unavailable, loading or counting fails, the result is invalid, or estimated input exceeds **12,000 tokens**. UTF-8 byte and character fallbacks are prohibited.
- **Independent response verification.** Verify `usage.prompt_tokens`, `usage.completion_tokens`, and `usage.total_tokens` independently for every live CityU response and record actual usage in the immutable v3 evaluation report.
- **Replacement condition.** If CityU publishes the exact deployed model revision and official tokenizer assets, a new ADR must supersede this amendment before the counter changes.
