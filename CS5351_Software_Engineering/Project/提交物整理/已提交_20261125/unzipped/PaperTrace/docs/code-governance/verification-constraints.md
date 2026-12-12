# Verification Constraints (D4)

Every pass must be tied to the same versions of code, tests, requirements, and configuration, along with the command, execution environment, exit code, and raw logs. The course Project brief requires three verification levels on p. 6 and six blocking gate categories on p. 10. This document does not claim full completion of D4 or D7.

## Three Levels of Verification

1. **Structural verification** covers the requirements schema, module and import boundaries, frozen-baseline diffs, typing and linting, dependency consistency, paths and permissions, security rules, and sensitive files. Static checks do not provide OS sandboxing, and parsing configuration does not intercept tool calls.
2. **Regression verification.** In the initialization environment, `.venv/bin/python -m pytest -c papertrace.pytest.ini test/offline` covers only `test/offline/`. Collect and report the complete prior regression suite from three sources separately. (1) Run all team tests in `test/offline/`. (2) Run runtime tests under `test/` outside the offline directory. (3) Run `tests/` and `packages/*/tests/` under the fixed upstream project configuration. Compare the complete upstream collection with the fixed baseline node IDs. Do not omit or silently mark tests. List each unauthorized live case as BLOCKED and never count a skip as a pass. Live execution requires both explicit operator selection of `--run-live` and independent human authorization for data, provider, model, and budget. External networking is disabled by default. Use the runner synchronized by the project lead and actual receipts as the authority for entry points and commands.
3. **Behavioral verification.** Fixed cases check provenance, human authorization, the three sets, freshness, failure handling, and model semantics. Fakes establish only deterministic behavior and input boundaries. Actual prompt/model evaluation requires approved data and provider, a fixed set, and actual thresholds. Evaluation lacking approval or execution is BLOCKED.

Each feature needs at least one positive case and one identifiable negative test. Every invariant needs an assertion that fails when the invariant is deliberately violated. Label tests with actual `FR-*` and `INV-*` IDs. A non-author must approve the test version before implementation and review it again after semantic changes. The generating agent cannot certify its own safety-critical code. Preserve actual RED/GREEN evidence without deleting failing assertions or changing thresholds to obtain a pass.

Preserve all six gate categories. These are pre-implementation test approval, static/security/dependency checks, the requirements schema, actual semantic evaluation, full prior regression, and an AI-use log for code or prompt changes. No gate may be removed, weakened, or reported as passing on the basis of skips, fakes, or an empty suite. Remote required checks count as enabled only after configuration readback and verification with a violating case and a valid control.

## Independence and Records

- Each PR must have an actual independent review using `docs/review-memo.md`. Use only `APPROVE`, `CHANGES REQUIRED`, or `REJECT`.
- Record significant bugs in `docs/bug-diary.md` and technical debt in `docs/debt-register.md`. Entries require factual evidence.
- D5 evidence requires actual student OpenCode sessions and human interventions. Hermes initialization, synthetic fixtures, and script outputs cannot substitute.
- Configure remote protections only after authorization, read them back, and verify them with deliberately violating PRs and valid controls. Mark them pending when readback evidence is absent.
