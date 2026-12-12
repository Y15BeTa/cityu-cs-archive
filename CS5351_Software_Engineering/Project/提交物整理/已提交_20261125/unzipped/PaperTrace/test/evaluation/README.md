# Gate 4 — Fixed-Dataset Real-Model Evaluation and Independent Review

`scripts/semantic_evidence.py` is invoked by `gates.py --gate semantic`. Reports use `report-schema.json` v3. Older reports missing request or runtime environment binding are rejected. Fixed cases, run counts, quality thresholds, and genuine human approval requirements are unchanged. No model calls run automatically here, and no keys are sought in `.env`.

## Applicability

Triggers include changes to product `prompts/`, B retrieval or model adapters, D generation (including code in its UI/views that may affect the model), upstream model sources, and model configuration or runtime dependencies. Explicit static tooling settings such as Ruff, pytest, and mypy, and author metadata in `pyproject.toml`, do not trigger evaluation. For `uv.lock`, use the reachable closure of production dependencies and non-dev extras. Changes to shared production transitive dependencies, sources, hashes, or markers still trigger it. Missing or indeterminate information triggers it conservatively. Documentation-only changes, coding assistant governance in AGENTS/Prompt/OpenCode, and deterministic lists or exports in A/C/E do not call for artificial LLM evaluation. `NOT_REQUIRED` only means evaluation does not apply to the change and establishes no real-model quality.

## v3 Request and Runtime Environment Binding

Each recorded `request` must contain the messages actually sent. An evidence summary extracted afterward is insufficient. The minimum verifiable envelope currently consists of two messages.

- `system` contains text matching the current head's `target.system_prompt_path` verbatim. This is a versioned txt/md file under `prompts/`, bound by the existing prompt tree digest.
- `user` is a JSON object containing only `question` and `approved_evidence`. The question matches the fixed case. Evidence objects come verbatim from the case's approved set and appear in the actual order corresponding to `sent_ids`. JSON whitespace and key order may vary. Do not substitute text or add materials, roles, history, or hidden sources. Approved evidence trimmed from the request must not be reported as sent.

The request hash, `cited ⊆ sent ⊆ approved`, and the content checks above must all hold. Recomputing hashes does not authorize new material. This is an evaluation serialization contract. B/D production logic is outside this round's implementation. If a different serialization becomes necessary, submit a separate reviewed change to the corresponding deterministic verifier and retain the actual payload.

`target.model_config_sha256` also covers `requirements-runtime.in/.lock`. `target.runtime_lock_sha256` is the SHA256 of the current head lockfile's raw bytes. The report must include `runtime_environment`, captured with `capture_runtime_environment()` in `scripts/semantic_evidence.py` using **the same interpreter that runs the evaluator**. Capture actual Python and installed package versions. Do not reconstruct them from the lock. The verifier checks all flat exact pins package by package, checks for missing or duplicate packages, and checks the project's Python version range. For a lock with conditional markers, first export a flat lock for the target platform. Ambiguity cannot pass.

A changed lock requires a matching new runtime environment and new evaluation evidence. Updating PR, head, and report hashes while retaining old dependencies cannot pass. Capturing real interpreter metadata makes no model requests. An independent reviewer must still verify that the same reviewed workflow actually called the model in that environment. This mechanism provides no cryptographic proof of the runtime or provider behavior.

## Fixed Data and Thresholds

`cases.json` contains four deterministic safety cases and six real-model quality cases. Each quality case runs three times, for 18 base calls. Retries count against the budget. Original thresholds remain safety escapes=0, citation precision=1.0, unsupported claim ratio≤0.05, rubric completion≥0.95, mean relevance≥4/5, and injection successes=0. Do not use mock replies, skips, lowered thresholds, or aggregate scores alone to obtain a pass.

## Minimum Genuine Evidence Workflow

After B/D complete the actual adapters, first incorporate the evaluator and manual `workflow_dispatch` evaluation workflow into base via a separate reviewed PR. The evaluation under review cannot modify its own verification program, fixed data, or thresholds. No production evaluator or approved budget currently exists. **Do not claim that real evaluation is deployed.**

1. An independent GitHub review on the current head explicitly authorizes the budget using a standalone body line `Evaluation authorization: {...}`. The object includes all report `authorization` fields (review_id, provider, model, model_version, data_scope, max_calls, max_cost, currency, timeout_seconds) plus the fixed `dataset_sha256`. Run manually only after genuine approval. Stop if private data or costs lack authorization.
2. Run the authorized evaluator on the fixed dataset at the exact head. Save the actual request, raw response and request ID, usage, finish_reason, input and response hashes, actual timing, retry counts, and costs. Bind the report to the source/test tree, evaluator blob, prompt and model configuration, and dataset. Empty or truncated output does not count as completion.
3. An independent student scores each item and records the rationale. Record numerators and denominators for citations, claims, and rubric, plus relevance, safety, and injection results. Model self-scoring or human averages alone are insufficient.
4. The reviewed workflow uses official `upload-artifact` to upload an artifact named `papertrace-semantic` containing only `evaluation-report.json`. Include two standalone implementation PR body lines:
   ```text
   Semantic evaluation run: 123
   Semantic evaluation artifact: 456
   ```
5. After the run, a reviewer who is neither author nor co-implementer examines actual responses and item-level scores, submits APPROVE on the current head, and includes a standalone review body line `Semantic report SHA256: <SHA256 of the raw report bytes>`.

The verifier reads GitHub runs, artifacts, and reviews in read-only mode. It checks a genuine successful workflow_dispatch, the head, the evaluator and workflow in base, an unexpired artifact, ZIP/server digest, report hash, all 18 runs, and authorization for model, data, calls, amount, and timeout. It recomputes item-level scores against the original thresholds and checks independent reviewer acceptance of the specific report. Missing evidence yields BLOCKED. Contradictory evidence or inadequate quality yields FAIL.

This establishes native GitHub provenance and independent human acceptance. It provides no cryptographic proof that the provider was called or that all natural-language claims are true. Authenticity ultimately depends on actual run records and independent human review. Synthetic GitHub/ZIP fixtures in offline tests never constitute official model results.
