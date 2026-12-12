# RAG Question Answering with Verifiable Citations

CS5481 Topic 5, Semester A 2026/27. Hong Kong tourism over a frozen four-document English Wikivoyage corpus.

## Snapshot and scope

This local integration candidate combines M5 commit `6ca8231dead7bf3d996ee35e4063f37a7f57a60f` and the M2 review at `fdc00dcdc6b864891cf6e18ebd5f10f981389dd8`, plus the local provenance repair described in `submission/LOCAL_CHANGES.md`. It has not been merged into GitHub main. Historical evaluation CSVs are unchanged. The formal set remains 24 answerable and five unanswerable questions; new candidate questions in `examples/` are not part of that set.

M1 owns data cleaning/chunking; M2 embedding/storage; M3 retrieval/CLI integration; M4 generation/citation checks; M5 evaluation and scoring. Names, student IDs, confirmed percentages and signatures belong in the group's contribution statement and slides.

## Setup

Use Python 3.10–3.12, preferably 3.12, from the repository root.

```bash
python -m venv .venv
# Activate .venv using the command appropriate for your operating system.
python -m pip install -r requirements.txt
```

## Offline verification

```bash
python -m unittest discover -s tests
python -m src.validate_eval_set --min-answerable 20 --min-unanswerable 5
python -m src.validate_summary --per-question results/per_question.csv --summary results/summary.csv
python -m src.evaluate --mode mock --output-dir tmp/mock
```

These commands do not call an LLM. Mock output is synthetic and must never be reported as measured performance. The package was checked with 97 offline tests, the frozen QA validator, summary recomputation and mock evaluation. No new live generation or real embedding build was performed for this package.

## Rebuild and retrieve

The committed chunks are the authoritative frozen inputs: A has 506 chunks, B has 225. Avoid regenerating them before comparing to the preserved results.

```bash
python -m src.embed_index build --strict
python -m src.embed_index verify
python main.py --stream A --query "What does the name Hong Kong mean in Cantonese?"
python -m src.evaluate --mode real --estimate-only
```

A real build downloads/loads the configured FastEmbed model and writes local SQLite indexes; model binaries and generated indexes are excluded from this archive. `embedding.version=main` does not pin an immutable artifact. The previously resolved model snapshot is recorded in `docs/vector_store.md`; rebuilds may differ if upstream artifacts change. Hash embeddings are only for offline smoke checks, never for experiment results.

## Live generation environment

M4 reads `LLM_API_URL`, `LLM_MODEL`, and `LLM_API_KEY` from the process environment. The agreed provider is `deepseek`, the configured model is `deepseek-flash`, and the full HTTPS endpoint is `https://api.deepseek.com/chat/completions`. Supply the key securely in the local environment; do not put it in files, screenshots, source archives or shell history.

Before an evaluation that can generate answers, `LLM_MODEL` must match `generation.model`. The runner checks a present mismatch before opening the backend and rechecks immediately before generation. Missing LLM variables are compatible with retrieval-only estimation. Main and evaluation have explicit request-bound gates; inspect the estimate and authorize the exact live-call ceiling only when intentionally rerunning. A full A/B run can issue up to 58 calls at retry_limit=0, depending on retrieved evidence. No such rerun is needed to inspect the saved results.

Future evaluation rows record `generation_model_actual` and the opened A/B index metadata (config fingerprint, source hash and SQLite SHA-256 when available). These fields do not retroactively establish the provenance of old CSV rows.

## Results and interpretation

A: Hit@5 23/24; answer accuracy 22/24; unanswerable refusal 3/5.
B: Hit@5 15/24; answer accuracy 16/24; unanswerable refusal 4/5.
Citation ID validity is 29/29 in both streams, including refusals; it does not demonstrate semantic faithfulness. The original M1_Q01/A network error is retained; its appended tagged rerun supplies the effective summary row. See `docs/evaluation.md` and `results/scoring_provenance.md` for the single-scorer/Claude-assisted protocol and tuning overlap.

## Layout and data rights

`src/` and `main.py`: source; `data/`: frozen corpus, chunks and QA; `prompts/`: prompt; `tests/`: offline checks; `results/`: preserved measured records; `docs/`: module notes. Older member writing, slides and speech drafts are omitted from this source archive; the assembled artifacts are distributed alongside it. See `THIRD_PARTY_NOTICES.md` for Wikivoyage attribution and licensing.
