# PaperTrace

> The GitHub repository `537Lab/PaperTrace` preserves `docs/ai-use-log.yaml` verbatim for Gate 6 verification. This standalone submission ZIP rewrites workstation paths as repository-relative paths and includes the complete English companion. [English AI-use log](docs/ai-use-log.en.md)

See the [structural constraints](docs/code-governance/structural-constraints.md) and [verification constraints](docs/code-governance/verification-constraints.md).

PaperTrace is a local, audit-traceable literature evidence review workbench built on top of the frozen upstream PaperQA2 baseline (`c692d0dfeac4a0296599f7fe21a253a58b7ac12a`). It adds explicit corpus management, bounded retrieval, append-only human review decisions, deterministic release checks against actually sent evidence, immutable research history, and CI-enforced governance gates.

## Known Scope and Language Note

The ZIP retains the original Module E UI strings, multibyte boundary tests and fixtures, and frozen upstream strings unchanged to preserve exact test inputs and reproducibility of `pytest test/offline` after extraction. The offline suite uses the locked environment.

## Purpose & Architecture Overview

PaperTrace separates probabilistic LLM assistance from deterministic authorization and release control across five bounded modules (`src/papertrace/`), coordinated through shared contracts (`src/papertrace/contracts.py`) and a thin application entry point (`src/papertrace/app.py`):

| Module | Directory / Entry | Responsibility |
|---|---|---|
| **A — Library** | `src/papertrace/library/` | Authorized local import, document versions, and immutable corpus snapshots |
| **B — Retrieval** | `src/papertrace/retrieval/` | Verified retrieval and the sole direct PaperQA2 adapter boundary |
| **C — Review** | `src/papertrace/review/` | Append-only human review ledger and read-only approval projections |
| **D — Answer** | `src/papertrace/answer/` | Approved-evidence gating, refusal, controlled generation, and deterministic release |
| **E — Reports** | `src/papertrace/reports/` | Immutable history records, reopening, and redacted report export |
| **Shared App** | `src/papertrace/app.py` | Explicit port wiring across A–E and optional loopback-only Streamlit UI |

See [`architecture-blueprint.md`](architecture-blueprint.md), [`docs/architecture/adr/001-architecture.md`](docs/architecture/adr/001-architecture.md), [`docs/req/requirements.yaml`](docs/req/requirements.yaml), [`docs/architecture/trace-matrix.md`](docs/architecture/trace-matrix.md), and [`Report.md`](Report.md).

## File Organization & Repository Link

- **GitHub Repository**: https://github.com/537Lab/PaperTrace
- **Layout**:
  - `docs/req/` — Requirements registry (`requirements.yaml`), JSON Schema (`req-schema.json`), and PRD (`prd.yaml`)
  - `docs/architecture/` — Architecture Decision Records (`adr/`), invariants, trace matrix, permission model, evaluation logbook, and risk list
  - `docs/code-governance/` — Structural/verification constraints and MCP tool manifest
  - `docs/review-memo.md`, `docs/debt-register.md`, `docs/bug-diary.md` — Per-PR review record, technical debt register, and bug diary
  - `docs/ai-use-log.yaml` & `docs/ai-use-log.en.md` — Append-only AI-use ledger and English companion
  - `prompts/` — Versioned prompt templates (`prompt_v1.0.yaml`, `answer-system-v1.0.txt`)
  - `transcripts/` — Redacted, human-annotated OpenCode sessions (for example, `60506820-LiuYuewei.md`)
  - `src/papertrace/` — New modular source code; `src/paperqa/` and `packages/` remain frozen upstream baseline
  - `test/offline/`, `test/live/`, `test/evaluation/` — Isolated offline tests, explicit live tests, and fixed semantic evaluation harness
  - `.github/workflows/ci.yml` & `scripts/` — Automated CI gate runners and evidence verifiers

## Running the Workbench & Test Commands

Run the loopback-only Streamlit application from the repository root (with the locked environment):

```sh
PYTHONPATH=src .venv/bin/python -m streamlit run src/papertrace/app.py --server.address 127.0.0.1
```

### Offline Verification (Zero Network, Zero Credentials)

Because this standalone submission archive omits `.git`, `setuptools-scm` needs an explicit pretend version when installing editable packages (`paperqa` imports generated `paperqa.version`). In addition, `test/offline/` spans two locked environments matching CI: the initialization/lint lock (`requirements-init.lock`, `pydantic==2.14.3`, `ruff`, `mypy`) and the runtime lock (`requirements-runtime.lock`, `paperqa`, `lmi`, `litellm`, `pydantic==2.12.5`):

```sh
# 1. Editable install in a standalone ZIP checkout (no .git directory)
SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0 .venv-runtime/bin/pip install --no-build-isolation --no-deps -e . -e packages/paper-qa-pypdf

# 2. Initialization/lint environment (ruff, mypy, schema, ai-log, and init-lock offline tests)
.venv-init/bin/python -m ruff check --config papertrace.ruff.toml src/papertrace test/offline scripts
.venv-init/bin/python -m mypy --config-file mypy.ini src/papertrace
.venv-init/bin/python -m pytest -c papertrace.pytest.ini --disable-socket test/offline/test_contracts.py test/offline/test_gates.py test/offline/test_smoke_lint_baseline.py
.venv-init/bin/python scripts/gates.py --gate schema
.venv-init/bin/python scripts/gates.py --gate ai-log

# 3. Runtime environment (remaining PaperTrace + PaperQA2 offline suites under --disable-socket)
PYTHONPATH=src:packages/paper-qa-pypdf/src .venv-runtime/bin/python -m pytest -c papertrace.pytest.ini --disable-socket \
  --ignore=test/offline/test_contracts.py --ignore=test/offline/test_gates.py --ignore=test/offline/test_smoke_lint_baseline.py test/offline
```

*(Verified on the extracted `15d907b7` archive: `ruff` PASS, `mypy` PASS across 33 files, `178 passed` in the init lock, and `953 passed` in the runtime lock; 4 setup errors occur solely at `test/offline/test_b_answer_request.py:40`, whose fixture still asserts 6 prompt lines after PR #85 added 2 general answering rules to reach 8 lines and passed live evaluation.)*

### Live Tests & Full Regression Suite

- **Live tests (`test/live/`)**: Never run automatically in CI and never read repository `.env` files. Live execution requires an explicit operator command (`PAPERTRACE_RUN_LIVE=1`) with out-of-repo credentials (`~/.config/papertrace/agent.env`, mode `0600`) pointing to `https://llm.cs.cityu.edu.hk/v1` (`CS5351/DeepSeek-V4-Flash`). See [`test/live/README.md`](test/live/README.md).
- **Full regression suite (`full` scope)**: Invoked via `scripts/gates.py --gate regression --scope full` (covering `team-offline`, `team-runtime`, and the frozen upstream suite in `tests/` under `--disable-socket`). See [`docs/tooling/paperqa-runtime.md`](docs/tooling/paperqa-runtime.md).

## Six CI/CD Gates and Branch Protection

The repository workflow `.github/workflows/ci.yml` runs the six gates described in [`docs/ci/gates.md`](docs/ci/gates.md).

1. `test-approval` — Enforces pre-implementation independent test approval, exact blob preservation, and safety-path ADR/human review.
2. `static-analysis` — Runs pinned `ruff` and `mypy` across `src/papertrace`, `test/offline`, and `scripts`.
3. `schema` — Validates `docs/req/requirements.yaml` against `docs/req/req-schema.json`.
4. `semantic-evaluation` — Enforces fixed-dataset real-model semantic evaluation and independent blind scoring on prompt/generation changes.
5. `regression` — Executes the full offline, runtime, and frozen upstream test inventory without silent marker deselection.
6. `ai-use-log` — Enforces append-only AI-use disclosure integrity (`preserved=True`).

GitHub `main` branch protection requires five of six checks: `test-approval`, `static-analysis`, `schema`, `ai-use-log`, and `semantic-evaluation`. The final configuration has `strict: true`, `required_approving_review_count: 1`, and `dismiss_stale_reviews: true`. The merge sequence used zero `--admin` bypass. See the [final protection readback](evidence/main_branch_protection_final_5of6_20261125.json) and [Report.md Section 9](Report.md#9-governance-integrity-and-honest-limitations).
