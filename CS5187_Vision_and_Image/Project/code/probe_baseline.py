"""E0: verify that cached ResNet18 features reproduce the stage-1 ranking.

Compares the recomputed cosine ranking against both A1 rank lists:
  rankList_resnet18.txt  -> pure stage-1 (should match exactly)
  rankList_verified.txt  -> after SIFT+RANSAC rerank (expected to differ)
"""
import json

import numpy as np

from common import FEAT, OUT, load_feats, sim_matrix, load_ranklist, load_eval

G, Q, gnames, qnames, owner, boxes = load_feats()
nq = len(qnames)
S = sim_matrix(Q, G, owner, nq)
order = np.argsort(-S, axis=1)

rl1 = load_ranklist(FEAT / "rankList_resnet18.txt")
rl2 = load_ranklist(FEAT / "rankList_verified.txt")
ev = load_eval()

def agree(rl, k):
    t1 = t10 = 0
    ov = []
    for q in range(nq):
        mine = [int(x) for x in order[q, :k]]
        theirs = rl[q][:k]
        t1 += mine[0] == theirs[0]
        t10 += mine == theirs
        ov.append(len(set(mine) & set(theirs)) / k)
    return int(t1), int(t10), float(np.mean(ov))

a1_t1, a1_t10, a1_ov = agree(rl1, 10)
a2_t1, a2_t10, a2_ov = agree(rl2, 10)

gap = S[np.arange(nq), order[:, 0]] - S[np.arange(nq), order[:, 1]]
pq = np.array(ev["per_query"], dtype=float)
rate8 = (pq >= 8).mean(axis=1)

res = {
    "n_query": int(nq), "n_gallery": int(G.shape[0]), "dim": int(G.shape[1]),
    "stage1_top1_exact": a1_t1, "stage1_top10_exact": a1_t10, "stage1_top10_overlap": a1_ov,
    "verified_top1_exact": a2_t1, "verified_top10_exact": a2_t10, "verified_top10_overlap": a2_ov,
    "sim_gap_mean": float(gap.mean()), "sim_gap_median": float(np.median(gap)),
    "a1_rate8_mean": float(rate8.mean()), "a1_rate8_median": float(np.median(rate8)),
    "a1_inliers_mean": float(pq.mean()), "a1_inliers_median": float(np.median(pq)),
}
json.dump(res, open(OUT / "baseline_check.json", "w"), indent=2)
print(json.dumps(res, indent=2))
