"""Latency/memory measurement for the four configurations (same M5)."""
import json
import time

import numpy as np

from common import A1, OUT, ROOT, load_feats
import sys
sys.path.insert(0, str(A1))
import run_verify as rv  # noqa: E402
import cv2

DATA = ROOT / "data" / "full"
G, Q, gnames, qnames, owner, boxes = load_feats()
nq = len(qnames)
per_q = {q: [] for q in range(nq)}
for b, q in zip(boxes, owner):
    per_q[q].append(b)

t0 = time.perf_counter()
S = Q @ G.T
t_matmul = time.perf_counter() - t0
t0 = time.perf_counter()
Sfull = np.full((nq, len(gnames)), -1.0, np.float32)
for i, q in enumerate(owner):
    np.maximum(Sfull[q], S[i], out=Sfull[q])
t_gather = time.perf_counter() - t0
t0 = time.perf_counter()
orders = np.argsort(-Sfull, axis=1)[:, :40]
t_argsort = time.perf_counter() - t0

bf = cv2.BFMatcher(cv2.NORM_L2)
sift = rv.make_sift()
qs = list(range(5))
t0 = time.perf_counter()
for q in qs:
    qg = [rv.load_image(DATA / "query" / qnames[q], tuple(int(v) for v in b))[0] for b in per_q[q]]
    for j in orders[q][:40]:
        gj, _ = rv.load_image(DATA / "gallery" / gnames[int(j)])
        for g in qg:
            rv.verify(sift, g, gj, bf)
t_rerank40 = (time.perf_counter() - t0) / len(qs)

t0 = time.perf_counter()
for q in qs:
    qg = [rv.load_image(DATA / "query" / qnames[q], tuple(int(v) for v in b))[0] for b in per_q[q]]
    for j in orders[q][:10]:
        gj, _ = rv.load_image(DATA / "gallery" / gnames[int(j)])
        for g in qg:
            rv.verify(sift, g, gj, bf)
t_judge10 = (time.perf_counter() - t0) / len(qs)

res = {
    "n_gallery": int(len(gnames)), "n_query": nq,
    "matmul_50x28493_ms": round(t_matmul * 1000, 1),
    "max_over_boxes_ms": round(t_gather * 1000, 1),
    "top40_argsort_ms": round(t_argsort * 1000, 1),
    "rerank_40_candidates_s": round(t_rerank40, 2),
    "judge_10_candidates_s": round(t_judge10, 2),
    "feature_bytes_global": int(G.nbytes),
    "feature_bytes_regions": int(G.nbytes * 4),
}
json.dump(res, open(OUT / "timing.json", "w"), indent=2)
print(json.dumps(res, indent=2))
