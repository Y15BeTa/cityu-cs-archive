#!/usr/bin/env python3
"""Evaluate an opt-in, full-corpus M3 candidate-recovery experiment on real M1/M2 data.

This does NOT change the frozen M3/M5 baseline, M1 source labels or any index.
Requires a successful official M1 FastEmbed/SQLite run directory. No M4 calls.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import load_config
from src.retrieval import RetrievalConfig, load_backend, retrieve
from scripts.run_m3_official_m1 import load_jsonl, sha256_file, write_jsonl
from scripts.evaluate_m3_supplemental import (
    ALLOWED_DOCS, map_source_anchored_labels,
)


def _hit_at_5(hits: list[dict], gold_ids: list[str]) -> int:
    return int(bool(set(gold_ids) & {hit["chunk_id"] for hit in hits[:5]}))


def run(run_dir: Path, questions_path: Path, output_dir: Path) -> dict:
    run_dir = run_dir.resolve()
    questions_path = questions_path.resolve()
    output_dir = output_dir.resolve()
    manifest_path = run_dir / "run_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("data_status") != "official_m1_committed_corpus":
        raise RuntimeError("Refusing a non-official M1 corpus")
    if manifest["vector_store"]["m2_verification"]["failed"] != 0:
        raise RuntimeError("M2 index verification failed")
    if manifest["vector_store"]["index_manifest"].get("demo"):
        raise RuntimeError("Refusing a synthetic/demo vector index")

    config_path = run_dir / "resolved_config.yaml"
    if sha256_file(config_path) != manifest["resolved_config"]["sha256"]:
        raise RuntimeError("Resolved config bytes differ from the verified run")
    cfg = load_config(config_path)
    if cfg.get("embedding.provider") != "fastembed":
        raise RuntimeError("Only measured FastEmbed project indexes are eligible")
    if cfg.fingerprint() != manifest["vector_store"]["config_fingerprint"]:
        raise RuntimeError("Vector-affecting M2 index fingerprint mismatch")
    original = cfg.as_dict()
    settings = RetrievalConfig.from_mapping(original)
    if (
        settings.rerank_method != "hybrid_bm25"
        or settings.candidate_k != 100
        or settings.semantic_weight != 0.55
        or settings.location_weight != 8.0
    ):
        raise RuntimeError("Frozen original M3 settings changed; comparison invalid")

    records = {}
    for stream, expected_count in (("A", 506), ("B", 225)):
        path = run_dir / "data" / "chunks" / (stream + ".jsonl")
        expected_hash = manifest["m1"]["data_validation"]["strategies"][stream]["source_sha256"]
        if sha256_file(path) != expected_hash:
            raise RuntimeError(stream + " source chunks changed after validation")
        items = load_jsonl(path)
        records[stream] = {item["chunk_id"]: item for item in items}
        if len(records[stream]) != expected_count or len(items) != expected_count:
            raise RuntimeError(stream + " source chunk count/IDs invalid")

    cases = load_jsonl(questions_path)
    m1_tuning = load_jsonl(run_dir / "data/eval/m1_candidate_qa_mapped.jsonl")
    cleaned = {
        doc: (run_dir / "data" / "clean" / (doc + ".txt")).read_text(encoding="utf-8")
        for doc in sorted(ALLOWED_DOCS)
    }
    mapped = map_source_anchored_labels(
        cases, records, cleaned, {case["qid"] for case in m1_tuning}
    )
    cosine_config = copy.deepcopy(original)
    cosine_config["retrieval"]["rerank_method"] = "none"
    cosine_config["retrieval"].pop("candidate_k", None)
    full_config = copy.deepcopy(original)
    full_config["retrieval"]["rerank_method"] = "full_corpus_bm25"

    output_rows: list[dict] = []
    backend = load_backend("src.m2_adapter:create_backend", original)
    try:
        if set(backend.strategies()) != {"A", "B"}:
            raise RuntimeError("Both real M2 A/B indexes must be present")
        for stream, count in (("A", 506), ("B", 225)):
            index = backend.store.open(stream)
            if len(index) != count:
                raise RuntimeError(stream + " M2 index differs from the validated source")
        for case in mapped:
            for stream in ("A", "B"):
                gold = case["mapped_gold_ids"][stream]
                index = backend.store.open(stream)
                if not all(chunk_id in index for chunk_id in gold):
                    raise RuntimeError("M2 indexed gold evidence missing for " + case["qid"])
                t0 = time.perf_counter()
                dense = retrieve(case["question"], stream, top_k=100, backend=backend, config=cosine_config)
                dense_ms = round((time.perf_counter() - t0) * 1000, 3)
                t0 = time.perf_counter()
                frozen = retrieve(case["question"], stream, top_k=5, backend=backend, config=original)
                frozen_ms = round((time.perf_counter() - t0) * 1000, 3)
                t0 = time.perf_counter()
                exhaustive = retrieve(case["question"], stream, top_k=5, backend=backend, config=full_config)
                exhaustive_ms = round((time.perf_counter() - t0) * 1000, 3)
                output_rows.append({
                    "qid": case["qid"],
                    "doc_id": case["doc_id"],
                    "stream": stream,
                    "question": case["question"],
                    "gold_chunk_ids": gold,
                    "dense_candidate_hit_at_100": int(
                        bool(set(gold) & {hit["chunk_id"] for hit in dense})
                    ),
                    "frozen_hit_at_5": _hit_at_5(frozen, gold),
                    "full_corpus_hit_at_5": _hit_at_5(exhaustive, gold),
                    "dense_candidate_latency_ms": dense_ms,
                    "frozen_latency_ms": frozen_ms,
                    "full_corpus_latency_ms": exhaustive_ms,
                    "frozen_chunk_ids": [hit["chunk_id"] for hit in frozen],
                    "full_corpus_chunk_ids": [hit["chunk_id"] for hit in exhaustive],
                    "full_corpus_results": exhaustive,
                })
    finally:
        backend.close()

    streams = {}
    for stream in ("A", "B"):
        subset = [row for row in output_rows if row["stream"] == stream]
        n = len(subset)
        streams[stream] = {
            "questions": n,
            "dense_candidate_recall_at_100": sum(row["dense_candidate_hit_at_100"] for row in subset) / n,
            "frozen_hybrid_hit_at_5": sum(row["frozen_hit_at_5"] for row in subset) / n,
            "full_corpus_bm25_hit_at_5": sum(row["full_corpus_hit_at_5"] for row in subset) / n,
            "gained_qids": [row["qid"] for row in subset if row["full_corpus_hit_at_5"] > row["frozen_hit_at_5"]],
            "lost_qids": [row["qid"] for row in subset if row["full_corpus_hit_at_5"] < row["frozen_hit_at_5"]],
            "dense_candidate_miss_qids": [row["qid"] for row in subset if not row["dense_candidate_hit_at_100"]],
            "mean_latency_ms": {
                "frozen_hybrid": round(sum(row["frozen_latency_ms"] for row in subset) / n, 3),
                "full_corpus_bm25": round(sum(row["full_corpus_latency_ms"] for row in subset) / n, 3),
            },
        }
    summary = {
        "status": "REAL_M1_M2_EXPERIMENT_NOT_FROZEN_M5_RESULT",
        "m1_commit": manifest["m1"]["commit"],
        "m1_chunk_sha256": {
            stream: manifest["m1"]["data_validation"]["strategies"][stream]["source_sha256"]
            for stream in ("A", "B")
        },
        "resolved_config_sha256": sha256_file(config_path),
        "questions_sha256": sha256_file(questions_path),
        "label_status": "M3_developer_source_anchored_not_independently_reviewed",
        "method": "full_corpus_bm25 (experiment) vs hybrid_bm25 (frozen)",
        "streams": streams,
        "limitations": [
            "Evidence is developer-authored source-anchored, not independent M5 relevance judgment.",
            "A source-quote Gold chunk may have valid alternate evidence elsewhere.",
            "The full-index experiment is more expensive and is not suitable for unbounded corpora.",
            "No M4 generation or LLM-answer accuracy was evaluated.",
        ],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(output_dir / "per_question.jsonl", output_rows)
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--questions", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        run(args.run_dir, args.questions, args.output_dir)
    except Exception as exc:
        print("M3 FULL-CORPUS REAL EXPERIMENT FAILED: {}: {}".format(
            type(exc).__name__, exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
