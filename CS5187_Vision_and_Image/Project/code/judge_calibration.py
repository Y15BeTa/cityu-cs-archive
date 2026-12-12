"""Calibrate the SIFT+RANSAC judge against the 22-query human labels.

For every pooled candidate we recompute inliers between the query bbox crop and
the candidate, then ask: how well does "inliers >= t" predict the human label?
"""
import json

import numpy as np

from common import A1, OUT, ROOT, load_feats
import sys
sys.path.insert(0, str(A1))
import run_verify as rv  # noqa: E402

DATA = ROOT / "data" / "full"

G, Q, gnames, qnames, owner, boxes = load_feats()
per_q = {q: [] for q in range(len(qnames))}
for b, q in zip(boxes, owner):
    per_q[q].append(b)

pool = json.load(open(OUT / "audit" / "pool.json"))
labels = json.load(open(OUT / "audit_labels.json"))

import cv2
bf = cv2.BFMatcher(cv2.NORM_L2)
sift = rv.make_sift()

rows = []
for k, v in labels.items():
    if v.get("exclude"):
        continue
    q = int(k[1:]) - 1
    qgray = [rv.load_image(DATA / "query" / qnames[q], tuple(int(x) for x in b))[0]
             for b in per_q[q]]
    pos = set(i for i in v["pos"])
    for idx, gid in enumerate(pool[k], 1):
        gj, _ = rv.load_image(DATA / "gallery" / gnames[gid])
        best = 0
        for gq in qgray:
            inl, *_ = rv.verify(sift, gq, gj, bf)
            best = max(best, inl)
        rows.append({"q": q + 1, "y": int(idx in pos), "inl": best})
    print(f"  Q{q+1} done ({len(pool[k])} candidates)", flush=True)

json.dump(rows, open(OUT / "judge_calibration_rows.json", "w"))
y = np.array([r["y"] for r in rows])
s = np.array([r["inl"] for r in rows])

def prf(t):
    pred = s >= t
    tp = int((pred & (y == 1)).sum())
    fp = int((pred & (y == 0)).sum())
    fn = int((~pred & (y == 1)).sum())
    prec = tp / max(1, tp + fp)
    rec = tp / max(1, tp + fn)
    f1 = 2 * prec * rec / max(1e-9, prec + rec)
    return {"t": t, "precision": prec, "recall": rec, "f1": f1,
            "tp": tp, "fp": fp, "fn": fn}

table = [prf(t) for t in [2, 4, 6, 8, 10, 12, 16, 20]]
print("positives:", int(y.sum()), "of", len(y))
for r in table:
    print(f"  t={r['t']:>2}  P={r['precision']:.3f}  R={r['recall']:.3f}  F1={r['f1']:.3f}")
best = max(table, key=lambda r: r["f1"])
print("best F1 threshold:", best)
json.dump({"n": len(rows), "pos": int(y.sum()), "table": table, "best": best},
          open(OUT / "judge_calibration.json", "w"), indent=2)
