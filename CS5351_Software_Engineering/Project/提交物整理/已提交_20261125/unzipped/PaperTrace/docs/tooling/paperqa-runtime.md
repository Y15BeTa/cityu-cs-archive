# PaperQA2 Offline Runtime Smoke Test

## Purpose and Scope

This smoke test exercises the real `Docs.aadd` → `Docs.aget_evidence` → `Docs.aquery` path on the pinned upstream PaperQA2 checkout. It verifies dependency and API wiring and the boundary governing which evidence enters the final prompt. The upstream baseline is `c692d0dfeac4a0296599f7fe21a253a58b7ac12a`. The script imports source directly via `src/` and the bundled parser package source without an editable install, avoiding changes to `src/paperqa/version.py` by `setuptools_scm`.

The test uses a single handwritten synthetic `.txt` evidence file. Embedding, summary, and answer are local deterministic test doubles, and the answer is explicitly labeled `SIMULATED_OFFLINE_ANSWER:`. No private keys, real papers, real LLMs or providers, or paid calls are used. This smoke test covers neither production functionality nor real-model behavior. It does not verify answer quality, actual PDF parsing, Docling/OCR, retrieval services, or A–E business adapters.

## Environment and Locked Dependencies

The tested environment used Python `3.14.6` and uv `0.12.9` (`aarch64-apple-darwin`). `requirements-runtime.lock` was resolved from `requirements-runtime.in` and `.local/unblock/runtime/baseline-uv-constraints.txt` and currently contains **83 exactly pinned packages with hashes**. The lock is authoritative for all transitive dependency versions. Observed direct dependency versions follow.

| Purpose | Distribution versions |
|---|---|
| PaperQA API/runtime | `fhaviary==0.34.0`, `fhlmi==1.10.0`, `litellm==1.84.1`, `numpy==2.4.3`, `pydantic==2.12.5`, `pydantic-settings==2.16.1` |
| Other direct runtime dependencies | `anyio==4.12.1`, `html2text==2025.4.15`, `httpx==0.28.1`, `httpx-aiohttp==0.1.12`, `pybtex==0.25.1`, `rich==14.3.3`, `setuptools==82.0.1`, `tantivy==0.25.1`, `tenacity==9.1.4`, `tiktoken==0.12.0` |
| pytest / lightweight collection | `pytest==9.0.2`, `pytest-asyncio==1.3.0`, `pytest-recording==0.13.4`, `pytest-socket==0.8.1`, `pytest-subtests==0.15.0`, `pytest-timeout==2.4.0`, `typeguard==4.5.1` |

The environment did not install broad upstream dev/test extras, ML/Docling packages, or model weights. `pytest-socket` is required because `papertrace.pytest.ini` uses `--disable-socket` and upstream offline tests import `pytest_socket`. Pytest does not auto-discover this configuration filename, so explicitly pass `-c papertrace.pytest.ini` for the smoke test.

## Reproduction from the Repository Root

```bash
cd <your-cloned-PaperTrace-directory>
RUNTIME=.local/unblock/runtime
mkdir -p "$RUNTIME/home" "$RUNTIME/tmp" "$RUNTIME/cache" artifacts/verification
uv venv "$RUNTIME/.venv" --python 3.14
# Use the committed lock with hashes. Routine installation does not resolve it again or depend on auxiliary local constraints.
uv pip sync --python "$RUNTIME/.venv/bin/python" requirements-runtime.lock

PYTHONDONTWRITEBYTECODE=1 "$RUNTIME/.venv/bin/python" -m pytest \
  -c papertrace.pytest.ini \
  test/integration/test_paperqa_smoke.py -q

/usr/bin/env -i \
  PATH="$PWD/$RUNTIME/.venv/bin:/usr/bin:/bin" \
  HOME="$PWD/$RUNTIME/home" \
  TMPDIR="$PWD/$RUNTIME/tmp" \
  XDG_CACHE_HOME="$PWD/$RUNTIME/cache" \
  PYTHONNOUSERSITE=1 \
  PYTHONDONTWRITEBYTECODE=1 \
  "$PWD/$RUNTIME/.venv/bin/python" \
  scripts/paperqa_smoke.py --json \
  --report artifacts/verification/unblock-paperqa-smoke.json \
  | tee artifacts/verification/unblock-paperqa-smoke.txt
```

The test subprocess uses an allowlisted environment and does not inherit the caller's dotenv, user site-packages, or API keys. The script adds upstream `src/` and the bundled parser package source to `sys.path` itself. Keep the checkout uninstalled in editable mode for this smoke test. The script configures its own source paths.

## Offline Guarantees

- Set `LITELLM_LOCAL_MODEL_COST_MAP=True` before importing `lmi` or PaperQA to force LiteLLM to use its bundled local cost map and avoid its default import-time remote cost-map request. JSON records `source=local`, `url=null`, `is_env_forced=true`, and `fallback_reason=null` and asserts that no fallback after a remote failure occurred.
- During execution, patch `socket.socket.connect` and `connect_ex` so each connection attempt fails immediately and is counted. The actual report records `network_connect_attempts=0`. The pytest runner also disables networking with `--disable-socket` in `papertrace.pytest.ini` and `pytest-socket`.
- Local fakes intercept all LLM and embedding calls. There are no provider API calls. The real call path covers only PaperQA's local document, evidence, and prompt assembly.

## Verified Behavior

The positive case adds three synthetic sources, approved/excluded/pending, to the same `Docs`. Real retrieval obtains three candidate contexts. A new `PQASession` containing only the approved context then calls real aquery. The actual final user prompt contains the approved fact, and the full prompt text is saved in JSON. The report records `excluded_marker_in_final_prompt=false` and `pending_marker_in_final_prompt=false`. Use the actual JSON output for model method call counts. The simulated answer does not establish model quality.

The empty approved case retains all three documents in the same Docs but supplies a new session with zero contexts and returns a refusal. Embedding, summary, answer, and lazy retrieval call counts are all `0`. With `get_evidence_if_no_contexts=false`, it cannot fall back to implicit retrieval. Pre, post, and answer-iteration prompts are all `None`. The empty case returns a different session ID from the positive case and no contexts (`session_is_fresh=true`). It does not reuse prior positive case evidence.

## Actual Results and Evidence Files

- `artifacts/verification/unblock-paperqa-pytest.txt` records the integration smoke test with the specified ini and the result **1 passed**.
- `artifacts/verification/unblock-paperqa-smoke.json` is the machine-readable report produced by the script with `status=PASS`, runtime versions, full final prompt, positive and negative call counts, LiteLLM cost-map provenance, and socket connection counts.
- `artifacts/verification/unblock-paperqa-smoke.txt` contains JSON stdout from the same script run.
- `artifacts/verification/unblock-paperqa-collection.txt` contains lightweight `--collect-only` output for `test/` with the same runtime and ini. The **historical snapshot collected 207 tests** with no collection errors. This is not the current total. The check verified collection alone and did not execute the full upstream or project test suites. It did not establish 207 passes.

### Lightweight Collection Command

```bash
RUNTIME=.local/unblock/runtime
/usr/bin/env -i \
  PATH="$PWD/$RUNTIME/.venv/bin:/usr/bin:/bin" \
  HOME="$PWD/$RUNTIME/home" \
  TMPDIR="$PWD/$RUNTIME/tmp" \
  XDG_CACHE_HOME="$PWD/$RUNTIME/cache" \
  PYTHONNOUSERSITE=1 \
  PYTHONDONTWRITEBYTECODE=1 \
  "$PWD/$RUNTIME/.venv/bin/python" -m pytest \
  -c papertrace.pytest.ini --collect-only -q -p no:cacheprovider test
```
