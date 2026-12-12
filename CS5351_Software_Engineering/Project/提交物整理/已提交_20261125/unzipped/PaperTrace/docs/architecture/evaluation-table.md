# Architecture Alternatives Comparison

> Qualitative comparison of design alternatives. The original decision was proposed for student approval. Performance and real-model evidence require separate runs.

## 1. Evaluation Basis and Hard Requirements

Pages 3 and 5 of the course project brief require real AI, deterministic boundaries, comparison of alternatives, and architecture constraints. Pages 6 and 10 require comprehensive governance and verification. Page 25 of the course introduction advocates low coupling, clear ownership, multiple ADD rounds, and waste reduction. It gives no project performance figures. [1][2]

Hard requirements take priority over convenience. Preserve the pinned PaperQA2 baseline. Deliver real functionality in A–E. Reserve accepted decisions for humans. Make zero generation calls for an empty approved set. Check the three sets and freshness. Preserve history. Deny code, data, and model access by default. Enforce the proposed 12k context limit. Prohibit untrusted pickle. Quick integration cannot compensate for failure to meet any hard requirement.

## 2. Comparison Against Common Criteria

| Dimension | O1 Unmodified high-level Agent/CLI + UI | O2 Thin five-module adapter (proposed) | O3 Rewrite or modify upstream core | O4 Multi-user frontend/backend + database service | O5 Focus on index recovery/physical revocation |
|---|---|---|---|---|---|
| Reuse of pinned baseline | Retains source but requires interception of defaults | Frozen source and sole B boundary | Extensive changes or replacement conflict with current constraints | Reuse possible with a substantial deployment layer | Touches index and lifecycle hotspots, likely affecting upstream |
| Human review before generation | Automatic retrieval and tool loops need separate controls | D pre-gate, C ledger, and direct controlled B session | Feasible at the cost of rebuilding existing features | Feasible with multi-user authorization and conflict handling | Requires review and release gates in addition to cache fixes |
| Zero factory/HTTP for empty sets | Avoid early factory in original aquery | D blocks before B. Verify with real spies | Feasible at high cost | Feasible. Check service startup side effects | Still needs independent D pre-gate |
| Three sets and freshness | Upstream contexts and sent can differ | Custom serializer, raw mapping, final lock | Maintain the entire chain | Cross-request and multi-writer concurrency controls | Can grow into multi-index transactions |
| Five-feature ownership | Can devolve into UI wrapping and configuration | Stable A–E contracts and clear end-to-end responsibilities | Hotspot conflicts and harder task boundaries | Deployment and frontend may absorb effort | Multiple people touch the same SearchIndex hotspot |
| Deployment and dependency burden | Low, with many implicit calls and indexes | Local Streamlit and files, one writer | High compatibility regression burden | High authentication, service, and migration burden | Medium to high, with native index and multiple stores |
| Deterministic offline acceptance | Partial checks possible with extra bypass controls | Clear contracts, outbound spies, clocks, provenance, and races | Feasible with a large test surface | Additional concurrency, network, and deployment tests | Suits fault injection. Native details need real runs |
| Cost and privacy boundary | Default metadata/enrichment/Agent paths | Disabled by default with explicit controlled call inventory | Review all custom paths | Added networking and multi-user secret management | Most reliability work can be offline. RAG still requires approval |
| Risk of duplicating upstream | Existing capabilities cannot be claimed as original | Human review, authorization, and provenance are the application increment | High risk of rebuilding existing RAG | Large UI/services are outside main course contribution | Several bugs already have public PRs, increasing attribution burden |
| Current disposition | Do not adopt directly | **Proposed, conditional** | Reject | Defer | Future option outside MVP |

The comparison uses no unsubstantiated weighted sum or invented measures such as “30% faster” or “50% cheaper.” O2's low coupling and testability follow from boundary design. Runtime superiority has not been established.

## 3. How Source Evidence Affects the Choice

| Evidence | Effect on alternatives |
|---|---|
| `docs.py:602–624` constructs the factory first and can retrieve automatically. `:626–639,694–711` add pre/post calls [3] | High-level flows cannot replace human authorization. O2 gates in D before controlled B |
| `settings.py:1179–1250` selects contexts by relevance and count only [5] | Team implements token cap and sent tracking. Existing serializer supplies no hard budget |
| `types.py:304–316,400–402,480–515` handles ID, used_contexts, and formatting cleanup [4] | New provenance IDs and raw checks keep valid keys distinct from authorization and actual transmission |
| `agents/search.py:86–93,242–257` has two pickle entry points [7] | Exclude third-party index imports in this phase. Estimate a complete O5 migration separately |
| `agents/main.py:121–124,155–183` constructs indexes and falls back outside timeout [8] | Extra high-level Agent calls are hard to fully control. Disable by default. The fake-agent name says nothing about billing |
| Main and optional parser licenses differ [10][11] | Explicit minimal PDF text route. Review additional parsers and paper distribution separately |

## 4. O2 Acceptance Conditions and Experiment Plan

| Decision assumption | Real verification required | Response to failure |
|---|---|---|
| B can adapt low-level APIs without upstream changes | Offline adapter smoke in an isolated environment, explicit model objects, one-to-one raw alias mapping | Narrow upstream entry points first. Reopen ADR if incomplete. No unilateral core changes |
| The sole gateway covers all claimed calls | Factory/SDK/HTTP spies covering ingestion embedding, summary, and retry | Keep disabled by default. Close each path before authorization and withhold full-chain safety claims |
| Single-writer files suit MVP | Negative tests for crashes, partial writes, lock conflicts, release TOCTOU | Narrow concurrency. Reconsider a database only for an actual multi-user requirement |
| 12k/9k/2k suits selected model | Offline bounds and reinjection tests with pinned tokenizer, followed by approved model protocol acceptance | Use a smaller window or smaller data. Do not publish after merely truncating input |
| Live answers meet quality requirements | Fixed eval set, human annotation rubric, and approved live model receipts. Freeze thresholds after baselining | Disclose shortfall, adjust design or evidence, and re-evaluate. Never fabricate PASS |
| Feature ownership supports role rotation | Genuine human review of module plans/tests/PRs plus rotation records | Retain feature ownership and rotate process duties. No permanent manager |

Current status. No dynamic performance comparison or live semantic data was generated for this table. Refer to the coordinating execution receipts for contract and basic checks. D5, test and plan approval, remote gates, and model budgets still require separate student confirmation or authorization.

## 5. Decision Boundary

ADR-001 recorded O2 as `accepted-limited-scope` on 2026-11-21 for the initial D slice, C-to-D projection, and B-to-D generation boundary. All five modules were subsequently developed through supervised OpenCode rounds and merged into `main`. See reopening conditions and historical options in [ADR-001](adr/001-architecture.md) and [option-ledger.md](option-ledger.md).

## Sources

[1] urn:sha256:6af742d3cbc0973b056a084ba54ff413a5885b1bb4d6a97b0b08b93f64f2ef7e — CS5351-2026-2027-project.pdf (local verbatim extraction, 10 pages)
[2] urn:sha256:16d399f7ca14e0c49dea382cec3893bbee8f589edcaee5131f10fad257d3acb5 — cs5351-2026-2027-introduction.pdf (local verbatim extraction, 27 pages)
[3] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/docs.py — Pinned baseline src/paperqa/docs.py
[4] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/types.py — Pinned baseline src/paperqa/types.py
[5] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/settings.py — Pinned baseline src/paperqa/settings.py
[7] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/search.py — Pinned baseline src/paperqa/agents/search.py
[8] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/main.py — Pinned baseline src/paperqa/agents/main.py
[10] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/pyproject.toml — Pinned baseline pyproject.toml
[11] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/packages/paper-qa-pymupdf/pyproject.toml — Pinned baseline PyMuPDF subpackage license declaration
