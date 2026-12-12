# PR #65 exact-head E core review

Recorded: 2026-11-25 09:28 HKT

Approved at exact HEAD 50f356e402e9ab54e708a31e735e2590f7ce9012, following a Codex-assisted review requested by the supervising student. This review did not author the E implementation or tests.

Verified clean inheritance onto main b4a9d71e94c0d8e13f4076881a7f60334f2af90d. Both that main and approved PR #8 test HEAD 1506de96a8da396d2e6852c7abccd8a8ecde8b25 are ancestors. The new inheritance commit was created after fresh test approval 6050021104. All four E source files, ADR-004 and E design documents match prior delivery #26 / 871ecd0a456fa7cf99138a81171adc6ae7bbfa84; approved tests and fixture match #8 exactly. The only differences from main are the E delivery and AI disclosure. All 31 main AI entries retain their semantic content, with six additional entries and no duplicate IDs; YAML formatting was normalized, so byte-prefix identity is not claimed. Historical OpenCode provenance is retained as inherited work, not represented as a new generation session.

Reviewed record associations/digest binding, recursive metadata rejection and validation of the exact serialized bytes before persistence, exclusive append-only publication/cleanup, trusted excerpt-grant verification and recursive export redaction. Accept ADR-004's E-local design within its stated boundaries: host-controlled history ancestors, hard-link-capable filesystem, application-supplied trusted grant verifier, and no final publication transaction.

Independent exact-snapshot verification with sockets disabled:
- 88 E tests + 32 entrypoint tests: 120 passed.
- Complete team offline suite: 534 passed, 2 skipped (OpenCode executable absent).
- Full configured Ruff passed; mypy passed for 16 source files.
- Schema, AI-use log, AST architecture and frozen upstream baseline checks passed.

The pre-review remote Gate 1 failure was independently read as independent-approve-missing. Other CI, including full upstream regression, remains separately accountable; these local results do not waive it. No product-model calls or live semantic evaluation were performed.

Keep #65 Draft, OPEN and unmerged, and keep #8 open. This approval covers this E core revision and ADR scope, not the separate E page, real B/C/D application wiring, a trusted permission issuer, or atomic final release/save integration. Refresh required checks after this approval and review any subsequent SHA separately.

Actual GitHub submission: review 6050139876, APPROVED at 2026-11-25T01:25:49Z, by Y15BeTa. Readback confirms exact HEAD, Draft, OPEN and unmerged.

Approval-triggered run 45525694689: test-approval, static-analysis, schema, ai-use-log and semantic-evaluation succeeded. Regression remained in progress at this readback; no full upstream or real-model success is asserted. The semantic workflow status is distinct from a real evaluation run. Raw inherited OpenCode sessions were not independently re-opened.

Private evidence: [20261125_PR65_Review_Evidence.json](20261125_PR65_Review_Evidence.json).
