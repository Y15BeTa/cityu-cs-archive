# RAG Question Answering with Verifiable Citations

CS5481 group project, Semester A 2026/27.

| Name | Student ID | Module |
|---|---|---|
| TODO | TODO | M1 Data collection, cleaning and chunking |
| TODO | TODO | M2 Document embedding and vector store |
| TODO | TODO | M3 Question embedding and semantic retrieval |
| TODO | TODO | M4 LLM generation with citations |
| TODO | TODO | M5 Evaluation and A/B comparison |

**Sini YANG 60560744** is the repository owner.

---

## 1. Repository layout

```
src/          pipeline code, one file per module (see src/README.md)
data/         manifest, cleaned text, A/B chunks, evaluation questions
artifacts/    vector databases (NOT committed, rebuild from chunks)
prompts/      generation prompt versions
examples/     small real examples per module
results/      per-question records and summary tables
docs/         one method note per module
writing/      m1..m5 report sections (one file per member)
slides/       m1..m5 slides (one file per member)
speaking/     m1..m5 speech notes (one file per member)
submission/   final merged report, slides and contribution sheet
```

Every folder has a `README.md` stating who owns it and what goes in it.

## 2. Who owns what

| Member | Code | Data | Docs |
|---|---|---|---|
| M1 | `src/prepare.py` | `data/manifest.csv`, `data/clean/`, `data/chunks/` | `docs/data_notes.md` |
| M2 | `src/embed_index.py`, `src/vector_store.py` | `artifacts/vector_db/` | `docs/vector_store.md` |
| M3 | `src/retrieval.py`, `main.py` | `examples/retrieval_sample.json` | `docs/retrieval.md` |
| M4 | `src/generate.py` | `prompts/`, `examples/generation_cases.jsonl` | `docs/generation.md` |
| M5 | `src/evaluate.py` | `data/eval/`, `results/` | `docs/evaluation.md` |

Shared files that need a review before merging: `README.md`, `config.yaml`,
`main.py`.

## 3. Branch and pull request rules

**Never push directly to `main`.** `main` must always stay runnable.

One branch per member:

| Member | Branch |
|---|---|
| M1 | `m1-data` |
| M2 | `m2-vector` |
| M3 | `m3-retrieval` |
| M4 | `m4-generation` |
| M5 | `m5-eval` |

```bash
# first time
git clone https://github.com/Yangliz08/CS5481-teamproject.git
cd CS5481-teamproject
git checkout -b m1-data            # use YOUR branch name

# before starting work each day
git checkout main
git pull origin main
git checkout m1-data
git merge main

# when a piece is done
git add .
git commit -m "M1: add A/B chunking, 800/1600 chars"
git push -u origin m1-data
```

Then open a Pull Request on GitHub and ask one other member to review it.

## 4. What not to commit

`.gitignore` already excludes these:

- `*.parquet`, `train.csv`, large raw data
- `artifacts/vector_db/` (commit the rebuild command instead)
- `.env` and any file containing an API key

Large files go through the group chat. Commit a small sample (e.g. the first 10
chunks) so others can verify the format.

## 5. Running the pipeline

```bash
pip install -r requirements.txt   # TODO: M1 creates this after the first run

export LLM_API_KEY=...            # never commit this

python src/prepare.py             # M1: build manifest, clean text, A/B chunks
python src/embed_index.py         # M2: build both vector stores
python src/retrieval.py --stream A --query "..."   # M3
python main.py --stream A --query "..."            # M3 + M4 end to end
python src/evaluate.py            # M5: run both streams, write results/
```

## 6. Milestones

| Date | Checkpoint |
|---|---|
| Nov 15 | Members claimed, topic and config agreed, each member drafted questions |
| Nov 16-17 | One real question answered end to end with a citation |
| Nov 18 | M1 chunks, M2 index and M3 retrieval runnable; M5 question set verified |
| Nov 20-21 | M4 generation connected; full pipeline verified; A/B results and failure analysis done |
| Nov 22-23 | Each member submits report section, slides and speech; merge, proofread, rehearse |
| Nov 24 | Internal submission target (confirm the official deadline with the TA) |
