# Source package - CS5481 Group 33 (Topic 5)

Hong Kong tourism question answering with verifiable citations. This archive is the source code and frozen data submitted with the group report.

## Provenance

- Base: branch `m5-eval` at `6ca8231dead7bf3d996ee35e4063f37a7f57a60f` (integrated M1-M4 pipeline plus M5 evaluation).
- M2 review branch: `fdc00dcdc6b864891cf6e18ebd5f10f981389dd8`; the provenance repair is documented in `submission/LOCAL_CHANGES.md`.
- Added for this archive: `scripts/evaluate_m3_full_corpus.py` from branch `m3-retrieval` at `6bb6bee8cd95c15813efb5ca410b2e911f83a5d5`, the opt-in full-index retrieval experiment reported in Section 2.4 and Appendix A.2.
- Repository (private): https://github.com/Yangliz08/CS5481-teamproject
- Frozen inputs are byte-identical to the recorded run; see `submission/FROZEN_INPUTS_SHA256.json`.

## Layout

| Path | Contents |
| --- | --- |
| `main.py` | Retrieval CLI (M3), optional M4 generation behind an explicit call gate |
| `src/` | M1 cleaning/chunking, M2 embeddings and vector store, M3 retrieval, M4 generation and citation checks, M5 evaluation and summary rebuild |
| `scripts/` | Run and evaluation entry points, including the M3 full-index experiment |
| `data/` | Frozen manifest, cleaned text, A/B chunks, QA set (source of record) |
| `results/` | Measured per-question records, summaries, ablation table, scoring provenance |
| `prompts/` | Versioned generation prompt (`answer_v1`) |
| `config.yaml` | Retrieval, embedding and generation settings used for the reported run |
| `docs/` | One method note per module |
| `tests/` | Offline test suite |
| `submission/` | Provenance, verification record and change log for this archive |

## Reproduce the reported numbers without an API key

```bash
python -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python -m src.validate_eval_set --min-answerable 20 --min-unanswerable 5
python -m src.validate_summary --per-question results/per_question.csv --summary results/summary.csv
python -m src.evaluate --mode mock --output-dir tmp/mock
```

None of these commands contacts an LLM. The mock run is synthetic and must not be read as measured accuracy.

## Rebuild the indexes and retrieve

```bash
python -m src.embed_index build --strict
python -m src.embed_index verify
python main.py --stream A --query "What does the name Hong Kong mean in Cantonese?"
```

A real build downloads the configured FastEmbed model; model binaries and generated SQLite indexes are not included, because they are rebuilt from the frozen chunks.

## Live generation (optional)

`src/generate.py` reads `LLM_API_URL`, `LLM_MODEL` and `LLM_API_KEY` from the environment. No key, endpoint credential or personal access token is included in this archive. `main.py` and the evaluator require an explicit maximum-call ceiling before any paid request.

## How this maps to the report

| Report section | Code and evidence |
| --- | --- |
| 1.1 corpus and traceability | `data/manifest.csv`, `data/raw/`, `data/clean/`, `docs/data_notes.md` |
| 1.2 chunking comparison | `src/make_demo_chunks.py`, `data/chunks/A.jsonl`, `data/chunks/B.jsonl`, `src/validate_chunks.py` |
| 2.1-2.3 embeddings, vector store, build controls | `src/embeddings.py`, `src/vector_store.py`, `src/embed_index.py`, `docs/vector_store.md` |
| 2.4-2.6 retrieval, hybrid rerank, full-index experiment | `src/retrieval.py`, `main.py`, `scripts/evaluate_m3_full_corpus.py`, `docs/retrieval.md` |
| 2.7-2.8 generation and frozen settings | `src/generate.py`, `prompts/answer_v1.txt`, `config.yaml`, `docs/generation.md` |
| 3 experiments | `data/eval/qa.jsonl`, `results/per_question.csv`, `results/summary.csv`, `results/ablation_hit_at_k.csv` |
| 4 discussions and Appendix A | `results/failure_cases.md`, `results/m3_failure_analysis.md`, `results/scoring_provenance.md`, `docs/evaluation.md` |

## Notes

- All documentation, comments and metadata added by the group are in English. The frozen Wikivoyage source text and the frozen per-question CSV contain Chinese characters that are part of the original source and scoring records; they are left untouched to preserve byte-level provenance.
- The report's manual scoring came from a single rater with Claude assistance; `results/scoring_provenance.md` states this limit.
- This archive is self-contained: no network access, paid API call or external download is required to inspect the reported results.
