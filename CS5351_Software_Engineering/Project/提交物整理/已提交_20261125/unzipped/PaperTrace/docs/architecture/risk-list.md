# Risks and Open Questions

> Known risks and proposed responses from the architecture round. Each closure requires evidence for its target revision.

| Risk ID | Assumption / risk and evidence level | Review trigger | Action and owner | Closure evidence |
|---|---|---|---|---|
| R-01 | Thin B adapter can cover every PaperQA2 path claimed as controlled. Static evidence only | Factory/SDK/HTTP spy sees an unlisted attempt, hidden retry, or preprocessing bypass | B disables the path immediately and D stops release. Narrow entry point or reopen ADR | Actual positive and negative probes for every call/disablement matrix entry beyond answer |
| R-02 | JSON can forge human fields. The contractual human literal does not establish authenticity | A command outside the explicit UI human path reaches ledger, or refresh/recovery auto-accepts | C isolates event, makes workspace read-only, and requires actual re-review | C interaction, replay, and ledger tests plus D rejecting caller-supplied projections |
| R-03 | TOCTOU between freshness check and persistence | A/C updates after check and E still stores released | Recheck under D→E single-writer critical section. Treat old result as stale | Controlled scheduling/fault injection during generation and before commit |
| R-04 | SHA and locator check identity/location only, with no guarantee of PDF comprehension or scientific truth | Same parser cannot recover text, or humans find table, scan, or semantic error | B blocks unlocatable evidence, C checks source, D displays uncertainty | Pinned parser and location cases plus human rubric. Approve live semantic eval separately |
| R-05 | Local files suit one writer and cannot act as a multi-user database | Second writer, lock issue, partial write after crash, or full disk | A/C/E reject writes or go read-only and retain staging. Never report false success | Lock, partial-write, recovery, and history hash tests. New ADR if needed |
| R-06 | Default local PDF path can trigger model/metadata/enrichment, as shown by source | Default aadd/aquery or network on factory initialization | B uses explicit settings and controlled objects, with all models off by default. Stop on COST gate failure | Separate factory/SDK/transport meters and 0 attempts before authorization |
| R-07 | External SDK retry, usage, pricing, and cancellation behavior remain incompletely checked | HTTP count exceeds reservation, missing usage, or provider exceeds cap | B freezes new requests, marks ledger unknown, and avoids automatic retries or model switching | Approved provider/model protocol tests and reconciliation independent of session.cost |
| R-08 | 12k/9k/2k are engineering proposals without measured optimum | Approved window/framing does not fit or critical layers alone are too large | D applies stricter limit or refuses. B recounts final payload | Pinned tokenizer, boundary and reinjection tests, student approval |
| R-09 | Third-party index pickle deserialization can execute code, and mapping has its own loader. Paths confirmed in source | Request to import shared/downloaded indexes or automatically unpack for migration | A/B reject before loader and request originals. No malicious PoC | Rejection test and loader spy. Separate ADR for format migration |
| R-10 | Coding permission rules may differ from actual execution boundary | Shell/plugin bypass, frozen-source writes, or reads of external sentinel | Stop session, inspect diff, revoke access. Config owner runs current-version positive and negative checks | Real OpenCode version, schema, rule loading, and harmless probe receipts |
| R-11 | Paper text, questions, config, or logs may contain secrets or copyrighted data | Export exposes host paths, full text, real identity, or config secrets | E blocks via allowlist. Minimal events omit secrets. Holder handles data | Synthetic sentinel, controlled path scan, and per-item license review |
| R-12 | Main Apache license does not cover all parsers or papers. Source declarations differ | Planned PyMuPDF/Docling/model package installation or public PDF distribution | Dependency owner/student checks licenses first. MVP pins minimal text parser | Dependency and data license list. Root license alone grants no blanket permission |
| R-13 | All prior suites require extra dependencies or live budget | Team-only tests described as full regression, or skips/xfails conflated | Verify retains full inventory and BLOCKED status. Course gate remains | Actual execution or recognized scope for all prior suites and instructor clarification |
| R-14 | Live semantic eval for prompt/model changes remains incomplete | Stub, old cassette, or self-reported PASS offered as fresh result | GOV-02 blocks production/merge. Request explicit budget and fixed eval | Real receipt identifying model, data, prompt, usage, and thresholds |
| R-15 | GitHub required checks and branch protection need an administrator | Local scripts used to claim protection, or unilateral push | Withhold remote completion claims. Request explicit repository owner/permission | Read back exact rules, verify failing PR cannot merge, and use valid control |
| R-16 | D5 count, “from scratch,” and baseline reuse are ambiguous | No instructor interpretation before formal development/submission | Students check original and latest notices. AI does not choose the convenient interpretation | Genuine clarification of original pages 2/6 |
| R-17 | Designated OpenCode differs from initialization tool | Initialization documents or AI support records relabeled D5 | Keep candid AI-use disclosure. Students supervise actual OpenCode sessions later | Verify applicability of course introduction pages 5/20 and retain raw transcript |
| R-18 | Only Week13 is stated. Final D6 identity/layout differ from this anonymous round | Exact date, identity, contribution, or reflection supplied without facts | Students check current notice and add real identity/reflection in final submission. No fabrication | Exact Week13 deadline and confirmation of D6 format and actual contributions |
| R-19 | New snapshots and re-review add effort. Automatic migration would bypass review | Plan to copy old accepted status to new snapshot or reuse session | C retains original authority, D uses new turn. Propose explicit human migration before optimization | Actual user need, new ledger operation tests, ADR approval |
| R-20 | Parallel authoring can cause contract, requirements, and document drift | Mismatched fields, INV numbers, paths, or state enums | Check integration against contracts and registry. Stop on safety differences and reconcile jointly | Cross-document checks, one canonical text, exact commit/version verification |

## Sources and Pending Course Clarifications

R-01/06/07 come from `docs.py:171–311,360–386,492–624`, `core.py:233–400`, and `types.py:414–433`. These are static call sites and no losses were measured. R-09's two loaders are at `agents/search.py:86–93,242–257`. [3][6][4][7]

R-12's differences follow from root and PyMuPDF subpackage declarations. A legal review of all dependencies remains open. [10][11]

Keep factual statements and interpretations distinct for project brief pages 2/6 on D5, 5/9 on layout, 6–7 on D6, and 10 on six gates. The original course introduction was read for pages 5/20 on OpenCode, page 7 on Week13, and page 23 on video and keys. No deadline was inferred and no approval was fabricated. [1][2]

## Usage Policy

On a trigger, stop, isolate, or reject as specified, then create an ADR or verification task. No risk is marked closed. Omit unverified weighted values such as “5% probability, impact 10.” Record closure evidence in [evaluation-logbook.md](evaluation-logbook.md). Closure requires actual execution and student review. Models cannot accept risks.

## Sources

[1] urn:sha256:6af742d3cbc0973b056a084ba54ff413a5885b1bb4d6a97b0b08b93f64f2ef7e — CS5351-2026-2027-project.pdf (local verbatim extraction, 10 pages)
[2] urn:sha256:16d399f7ca14e0c49dea382cec3893bbee8f589edcaee5131f10fad257d3acb5 — cs5351-2026-2027-introduction.pdf (local verbatim extraction, 27 pages)
[3] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/docs.py — Pinned baseline src/paperqa/docs.py
[4] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/types.py — Pinned baseline src/paperqa/types.py
[6] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/core.py — Pinned baseline src/paperqa/core.py
[7] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/src/paperqa/agents/search.py — Pinned baseline src/paperqa/agents/search.py
[10] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/pyproject.toml — Pinned baseline pyproject.toml
[11] https://github.com/Future-House/paper-qa/blob/c692d0dfeac4a0296599f7fe21a253a58b7ac12a/packages/paper-qa-pymupdf/pyproject.toml — Pinned baseline PyMuPDF subpackage license declaration
