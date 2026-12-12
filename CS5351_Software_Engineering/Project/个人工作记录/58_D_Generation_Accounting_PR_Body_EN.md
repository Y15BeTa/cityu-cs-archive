The D generation service now preserves the configured B provider and model and the observed answer-model attempt count. It distinguishes an explicit zero, an unknown count, and absent accounting. The real gateway replay confirms that a simulated failure delivers one observed attempt and preserves the original exception cause.

Test approval PR: #42
Architecture decision: docs/architecture/adr/001-architecture.md

- Based on approved test commit `aa9283d1928299d0c50ae55272477cc52c593834` (review 6023890879). The complete test tree and approved design files match the test commit.
- The newly authored D source is `generation.py` and `b_gateway_adapter.py`. The draft restores exact dependency source from D #32 `6a98c9c7b2069c8329237c15e82bdbf60097c5c7` and B #34 `a9440e6767e9ba90642dbe5cf2bb46a526125540` because these paths are absent from `main`. The original scope of ADR-001 and the open review of the release check remain recorded in #32. This draft is for review and CI observation while the team coordinates those dependencies.
- Local verification on `c36ad0bffb5b7e7d0465e0b7309e14d2098c400d` used the existing runtime lock and generated version metadata from frozen upstream. 253 D/C tests and one PaperQA2 smoke test passed. Targeted Ruff, schema, and AI-use log passed. Mypy and the architecture import check passed on the identical source composition.
- The initialization environment recorded 580 passing tests, two skips, and three bridge cases blocked by absent `lmi`. Those bridge cases passed in the locked runtime. Full Ruff still reports the pre-existing I001 in the shared smoke script.
- Offline replay used the real A library, B gateway, C ledger, D coordinator, #41 renderer, and #35 E panel with synthetic text, scripted UI, and fake models. It verified save, reopen, safe exports, upstream error handling, and refusal of an old draft after a review reset. Publication returned `blocked / PUBLICATION_COMMIT_UNAVAILABLE`. Public runtime wiring, real semantic evaluation, and formal approval of this implementation remain pending.

### November 24 offline follow-up

The team test inventory passed locally with all 585 selected cases executed once on this head. The initialization interpreter passed 582 cases, including the two native OpenCode loopback tests with OpenCode 2.0.12. The locked runtime passed the three PaperQA2 bridge cases. The clean source snapshot avoids generated package metadata being read twice by the initialization interpreter. This was a local comparison with the existing test files. The trusted CI workflow still needs an agreed test environment and routing change.

The separate full regression run passed the PaperQA2 runtime smoke. The frozen upstream suite retained 126 passes and 48 failure events before the 210-second diagnostic timeout. A paired sample reproduced three upstream `SocketBlockedError` failures on both the base and this head. See the workflow run for the remote verdict. Detailed remote failure nodes were unavailable.

In the synthetic replay, resetting C during the answer attempt returned `STALE_REVIEW_DURING_GENERATION` with the answer and references cleared. Reimporting the A source during the attempt left a draft tied to its starting snapshot and the release check blocked it with `SNAPSHOT_SCOPE_MISMATCH`. The saved history remained unchanged. The next public-entrypoint slice needs to check freshness at handoff, and final publication still needs a protected token comparison and durable write.

### Save handoff replay

A second offline replay used the same pinned A, B, C, D and E components with the #41 renderer. Resetting C after generation produced `REVIEW_REVISION_STALE`. Reimporting A after generation produced `SNAPSHOT_SCOPE_MISMATCH`. The existing panel archived the old blocked record on an explicit click when the caller supplied no input error. In an isolated preflight prototype, the caller checked the current identities through D, cleared the stale pending record, and passed the error to E. Save was disabled in both cases and the existing history stayed byte stable. A current record whose sole release reason was `PUBLICATION_COMMIT_UNAVAILABLE` still supported explicit archival as a blocked record.

The prototype is harness code awaiting adoption by the public app and E owners. Formal publication requires an agreed token comparison and durable write in the same protected operation.
