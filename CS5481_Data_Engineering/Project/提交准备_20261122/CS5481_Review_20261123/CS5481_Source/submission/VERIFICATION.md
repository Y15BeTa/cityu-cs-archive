# Local verification on 22 November 2026

- Python 3.12.14: 97 offline unittest cases passed.
- QA validator: 29 records, 24 answerable and five unanswerable; structural/text-anchor checks passed.
- Summary validator: saved metrics recompute from preserved per-question rows.
- Mock evaluation completed; synthetic outputs were excluded from the archive and report.
- M1 chunks regenerated in memory on POSIX after path normalization: all 506 A records and 225 B records exactly match the frozen JSON records. No chunk files were overwritten.
- The frozen manifest, QA, chunks and three experimental CSV files byte-match the M2 review base; SHA-256 values are listed in FROZEN_INPUTS_SHA256.json.
- No new paid LLM calls, semantic embedding build, GitHub push or merge was performed.

Commands: `python -m unittest discover -s tests`; `python -m src.validate_eval_set --min-answerable 20 --min-unanswerable 5`; `python -m src.validate_summary --per-question results/per_question.csv --summary results/summary.csv`; `python -m src.evaluate --mode mock --output-dir tmp/mock`.

The 21/21 real M2 index checks are historical module evidence, not a fresh real-index verification in this packaging session.
