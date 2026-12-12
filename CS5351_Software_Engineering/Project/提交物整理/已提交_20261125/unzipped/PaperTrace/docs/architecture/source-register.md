# Architecture Source Register

This directory uses its own numbering for this round. All source links pin commit `c692d0dfeac4a0296599f7fe21a253a58b7ac12a`. The course and audit `urn:sha256` values are material fingerprints from the source manifest that was read. This subtask did not recompute the original PDF/ZIP hashes. Team files omit private absolute paths.

| Source | Material actually read / direct location | Evidence limit |
|---|---|---|
| [1] Project brief | Authorized full extraction of `CS5351-2026-2027-project.pdf`, PDF pages 1–10. p3 real AI/deterministic boundary, p4 role rotation, p5 architecture, p6 governance/three-layer verification/D5, p6–7 D6, p9 layout, p10 six gates | Local snapshot. Live Canvas and ambiguities about D5 count, baseline reuse, and blueprint placement require student confirmation |
| [2] Course introduction | Authorized full extraction of `cs5351-2026-2027-introduction.pdf`, PDF pages 1–27. p5/20 OpenCode, p6 evaluation model, p7 Week13, p23 video/keys, p25 ADD/low coupling/tokens | Week13 gives no exact date. Tool designation grants no model, spending, or external data transfer authorization |
| [3] `src/paperqa/docs.py` | 171–311 ingestion/prerequisite outbound calls, 340–386 embedding, 437–585 retrieval/summary, 588–721 answers/factories/evidence retrieval/pre/post | Static source only |
| [4] `src/paperqa/types.py` | 155–235 Text, 238–316 Context identity, 319–433 session/after-the-fact metering, 442–526 filtering/citation formatting | A valid key conveys no human authorization. Formatting proves no semantic claim |
| [5] `src/paperqa/settings.py` | 148–154 automatic retrieval, 169–184 parser, 235–275 details/media/defer, 411–421 pre/post, 756–830 defaults, 915–955 factories, 1179–1250 serializer | top-N/cutoff supplies no hard token cap. Default model strings have no project call approval |
| [6] `src/paperqa/core.py` | 227–400 summary/JSON/Context/local retries | Retries establish neither end-to-end budget enforcement nor quality |
| [7] `src/paperqa/agents/search.py` | 63–93 document pickle, 118–145 storage defaults, 242–274 mapping loader and filecheck | Two loaders. No malicious PoC executed this round |
| [8] `src/paperqa/agents/main.py` | 91–216 index construction, runner, fallback outside timeout, fake-agent entry point | A fake-agent can still use a real or billable model |
| [9] `src/paperqa/readers.py` | 92–143 PDF chunk page ranges | Exact sentence coordinates/bbox are outside guarantees |
| [10] `pyproject.toml` | 19–49 versions/dependencies, 53–61 license/distribution | Declared Python support does not establish local compatibility for every dependency |
| [11] PyMuPDF subpackage `pyproject.toml` | 9–12 AGPL declaration, 21–27 dependencies/license | Root Apache does not automatically cover optional packages or papers |
| [12] Audit handoff package | Read only the extracted 01–06 reports and final scope/technical review | Audit advice, historic narrow probes, and upstream CI are separate from this round's runs |
| [13] `src/paperqa/agents/env.py` | 243–272 clearing Docs in initial state, 309–345 tool flow | No human review ledger or complete persistent recovery |

## Labeling Rules

“Source-confirmed” refers only to control flow in pinned code. “Defined test” indicates a specification and leaves execution open. “Monitoring pending implementation” has no runtime receipt. “12k/9k/2k defaults” are engineering proposals awaiting approval. `proposed-awaiting-human` remains pending. Preserve genuine evidence for approvals, real OpenCode sessions, live model evaluation, and remote protections. AI must never fabricate it.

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
