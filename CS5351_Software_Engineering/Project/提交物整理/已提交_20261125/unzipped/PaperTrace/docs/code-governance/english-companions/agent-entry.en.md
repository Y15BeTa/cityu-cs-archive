# PaperTrace Coding Agent Entry Point

This project extends a pinned PaperQA2 baseline and preserves the original implementation. Read this file first, then `Prompt.md`. Submit a plan first and wait for genuine student approval of the plan and tests before developing within the authorized scope. The word "must" states a requirement. Evidence of compliance must be established separately.

## Reading Order
1. `Prompt.md`, `architecture-blueprint.md`, `.opencode/rules.md` (human maintenance only), and `.agent/rules.md`.
2. Your assigned module document from `docs/team/module-A.md` through `module-E.md`, the relevant entries in `docs/req/requirements.yaml`, `src/papertrace/contracts.py`, and the applicable integration contract sections.
3. Consult relevant ADRs, invariants, permissions, state, verification, and original course material as needed. Avoid reading the entire governance directory for a small change. See `docs/sources/course-compliance.md` for course references.

## Baseline, Directories, and Authority
- Baseline is `c692d0dfeac4a0296599f7fe21a253a58b7ac12a`, tagged `papertrace-upstream-baseline`.
- Frozen paths are `src/paperqa/`, `packages/`, `tests/`, `pyproject.toml`, `uv.lock`, and `LICENSE`. The upstream README and automated release workflows are preserved verbatim in `docs/upstream/`. The old workflows do not run automatically.
- Put new code only in `src/papertrace/` and shared definitions only in `contracts.py`. A=library, B=retrieval, C=review, D=answer, E=reports. Only B's adapter may directly import PaperQA2. D uses it through B's controlled answer port and must respect approval filtering. Do not create these feature implementations before team member development begins.
- Team tests live in `test/offline/` and `test/live/`. Preserve the original `tests/` unchanged. Initialization and full upstream regression are separate checks.
- Models only make suggestions. Humans authorize evidence. D's deterministic checks determine whether release is allowed. The UI and contract serialization cannot substitute for runtime authorization.
- Do not read `.local/`, credentials, environment secrets, or private directories. Do not push, alter Git settings, workflows, permissions, or human-maintained rules, import third-party pickle indexes, add dependencies, or make paid calls on your own.

## Executable Verification
```sh
.venv/bin/python -m pytest -c papertrace.pytest.ini test/offline
.venv/bin/python -m ruff check --config papertrace.ruff.toml src/papertrace test/offline scripts
.venv/bin/python -m mypy --config-file mypy.ini src/papertrace
.venv/bin/python scripts/gates.py --gate schema
```
Once the student confirms the module scope and routine offline tools for this round, routine edits, new files, and the exact configured offline commands within scope require no individual approval. Other shell commands default to ask, and high-impact operations still require separate approval. See `docs/ci/gates.md` and `INITIALIZATION_STATUS.md` for actual model, full regression, and remote human review status.

## Human Checkpoints
Requirement classification and planning → **Supervising student approves the plan** → Prepare only module tests, synthetic fixtures, and planning records (feature implementation prohibited) → **A non-implementer approves the exact test version in advance** → Restricted OpenCode implementation → Three levels of verification → Independent human PR review. Use the corresponding module role to prepare tests without authorization to implement source. Approval must be a genuine student action. Selecting a role proves nothing about approval. Preserve authentic records at each stage. Never fabricate approvals or attribute this round's Hermes engineering fixes to student OpenCode contributions. Changes to security-sensitive paths and shared contracts require an ADR and review by affected owners. Ordinary module details do not require individual ADRs. ADR-002 describes exceptions to the original baseline, which remains protected by frozen_check.
