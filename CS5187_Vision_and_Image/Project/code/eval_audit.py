"""Audit-based evaluation on the 25 test queries (pooled top-10, global vs regions)."""
import json
from pathlib import Path

import numpy as np

from common import OUT, load_feats

G, Q, gnames, qnames, owner, boxes = load_feats()
nq = len(qnames)
Sg = Q @ G.T
Sg_full = np.full((nq, len(gnames)), -1.0, np.float32)
for b, q in enumerate(owner):
    np.maximum(Sg_full[q], Sg[b], out=Sg_full[q])
Sr = np.load(OUT / "scores_regions.npy")

pool = {**json.load(open(OUT / "audit" / "pool.json")),
        **json.load(open(OUT / "audit" / "pool_dev.json"))}
labels = json.load(open(OUT / "audit_labels.json"))

def top10(S, q):
    return [int(j) for j in np.argsort(-S[q])[:10]]

def boot(x, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    ms = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)]
    return x.mean(), np.percentile(ms, 2.5), np.percentile(ms, 97.5)

methods = {"global": Sg_full, "regions": Sr}
rows = []
skip = set()
for k, v in labels.items():
    if v.get("exclude"):
        skip.add(k)

for k, v in labels.items():
    if k in skip:
        continue
    q = int(k[1:]) - 1
    ids = pool[k]
    pos_ids = {ids[i - 1] for i in v["pos"]}
    og, orr = top10(Sg_full, q), top10(Sr, q)
    row = {"q": q + 1, "n_pos_pool": len(pos_ids)}
    for name, order in [("global", og), ("regions", orr)]:
        rel = [1 if j in pos_ids else 0 for j in order]
        p10 = sum(rel) / 10.0
        hits, prec, ap = 0, [], 0.0
        for r, x in enumerate(rel, 1):
            if x:
                hits += 1
                ap += hits / r
        ap = ap / max(1, min(len(pos_ids), 10))
        row[name] = {"P@10": p10, "AP": ap, "hits": sum(rel)}
    # precision of items added by one method but not the other
    add_r = [j for j in orr if j not in og]
    add_g = [j for j in og if j not in orr]
    row["added_regions_prec"] = (sum(1 for j in add_r if j in pos_ids) / len(add_r)) if add_r else None
    row["added_global_prec"] = (sum(1 for j in add_g if j in pos_ids) / len(add_g)) if add_g else None
    row["n_added_regions"] = len(add_r)
    row["n_added_global"] = len(add_g)
    rows.append(row)

print(f"audited queries: {len(rows)}  (excluded: {sorted(skip)})")
for name in ["global", "regions"]:
    p = [r[name]["P@10"] for r in rows]
    a = [r[name]["AP"] for r in rows]
    pm, plo, phi = boot(p)
    am, alo, ahi = boot(a)
    print(f"{name:8s} P@10={pm:.3f} [{plo:.3f},{phi:.3f}]  mAP={am:.3f} [{alo:.3f},{ahi:.3f}]")

dp = np.array([r["regions"]["P@10"] for r in rows]) - np.array([r["global"]["P@10"] for r in rows])
dm, dlo, dhi = boot(dp)
print(f"paired delta P@10 (regions-global) = {dm:+.3f} [{dlo:+.3f},{dhi:+.3f}]")

adds_r = [r["added_regions_prec"] for r in rows if r["added_regions_prec"] is not None]
adds_g = [r["added_global_prec"] for r in rows if r["added_global_prec"] is not None]
print(f"precision of regions-only items: {np.mean(adds_r):.3f} over {sum(r['n_added_regions'] for r in rows)} items")
print(f"precision of global-only items:  {np.mean(adds_g):.3f} over {sum(r['n_added_global'] for r in rows)} items")

print("\nper query:")
for r in rows:
    print(f"  Q{r['q']:<2} pos_pool={r['n_pos_pool']:<2} "
          f"G {r['global']['hits']}/10  R {r['regions']['hits']}/10")

json.dump({"rows": rows, "summary": {
    "n": len(rows),
    "global_P10": boot([r["global"]["P@10"] for r in rows]),
    "regions_P10": boot([r["regions"]["P@10"] for r in rows]),
    "delta_P10": (dm, dlo, dhi),
}}, open(OUT / "audit_eval.json", "w"), indent=1)
