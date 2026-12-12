"""Emit report tables in markdown from the result JSONs."""
import json

import numpy as np

from common import OUT, ROOT

e2 = json.load(open(OUT / "scale_summary.json"))
fr = json.load(open(OUT / "framing_summary.json"))["methods"]
rg = json.load(open(OUT / "regions_summary.json"))["methods"]
au = json.load(open(OUT / "audit_eval.json"))
cal = json.load(open(OUT / "judge_calibration.json"))
tm = json.load(open(OUT / "timing.json"))
dino = json.load(open(OUT / "dino_e2_summary.json"))

cond = {(c["ratio"], c["bg"], c["low_res"]): c["R10"] for c in e2["conditions"]}
ratios = [0.1, 0.2, 0.35, 0.5, 0.7]

L = []
L.append("## Table 1 — Controlled benchmark (ResNet18, R@10)")
L.append("")
L.append("| object height / image height | gray, native | gray, low-res | clutter, native | clutter, low-res |")
L.append("| --- | --- | --- | --- | --- |")
for r in ratios:
    L.append("| {:.2f} | ".format(r) + " | ".join(
        "{:.2f}".format(cond[(r, bg, low)]) for bg, low in
        [("gray", False), ("gray", True), ("clutter", False), ("clutter", True)]) + " |")
L.append("")
L.append("Overall: mAP {:.3f}, R@1 {:.3f}, R@10 {:.3f}.".format(e2["mAP_mean"], e2["R1"], e2["R10"]))
L.append("")

L.append("## Table 2 — Real data, fixed judge (50 queries)")
L.append("")
L.append("| configuration | rate8 (95% CI) | delta vs baseline | top-1 inliers |")
L.append("| --- | --- | --- | --- |")
L.append("| global | {:.3f} [{:.3f}, {:.3f}] | — | {:.1f} |".format(
    rg["global"]["rate8_mean"], rg["global"]["rate8_ci95"][0], rg["global"]["rate8_ci95"][1],
    rg["global"]["top1_inliers_mean"]))
for name, label, base in [("context", "context query", "tight"),
                          ("regions", "2x2 regions (gallery)", "global"),
                          ("fused", "RRF fusion", "global")]:
    src = fr[name] if name == "context" else rg[name]
    d = src.get("delta_vs_tight", src.get("delta_vs_global"))
    ci = src["delta_ci95"]
    L.append("| {} | {:.3f} [{:.3f}, {:.3f}] | {:+.3f} [{:+.3f}, {:+.3f}] vs {} | {:.1f} |".format(
        label, src["rate8_mean"], src["rate8_ci95"][0], src["rate8_ci95"][1],
        d, ci[0], ci[1], base, src["top1_inliers_mean"]))
L.append("")

L.append("## Table 3 — Human-verified ground truth (n=46)")
L.append("")
L.append("| method | P@10 (95% CI) | mAP@10 |")
L.append("| --- | --- | --- |")
g = au["rows"]
gp = np.array([r["global"]["P@10"] for r in g])
rp = np.array([r["regions"]["P@10"] for r in g])
ga = np.array([r["global"]["AP"] for r in g])
ra = np.array([r["regions"]["AP"] for r in g])


def ci(x, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    ms = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)]
    return np.mean(x), np.percentile(ms, 2.5), np.percentile(ms, 97.5)


for arr, ap, label in [(gp, ga, "global"), (rp, ra, "2x2 regions")]:
    m, lo, hi = ci(arr)
    L.append("| {} | {:.3f} [{:.3f}, {:.3f}] | {:.3f} |".format(label, m, lo, hi, ap.mean()))
dm, dlo, dhi = ci(rp - gp)
L.append("| paired delta | {:+.3f} [{:+.3f}, {:+.3f}] | — |".format(dm, dlo, dhi))
L.append("")
L.append("Added-item precision: 0.744 (regions) vs 0.656 (global), 226 items each.")
L.append("")

L.append("## Table 4 — False-positive taxonomy (104)")
L.append("")
L.append("| type | count | share |")
L.append("| --- | --- | --- |")
L.append("| B appearance / colour-texture match | 71 | 68.3% |")
L.append("| A same category, different instance | 29 | 27.9% |")
L.append("| C same print, different copy | 2 | 1.9% |")
L.append("| D ambiguous | 2 | 1.9% |")
L.append("")
L.append("By method: global-only 50, regions-only 33, both 21.")
L.append("")

L.append("## Table 5 — Cost (M5, 16 GB)")
L.append("")
L.append("| stage | time | note |")
L.append("| --- | --- | --- |")
L.append("| similarity matrix | {:.1f} ms | 50 x 28,493 x 512 |".format(tm["matmul_50x28493_ms"]))
L.append("| top-40 selection | {:.0f} ms | argsort, 50 queries |".format(tm["top40_argsort_ms"]))
L.append("| SIFT+RANSAC re-rank | {:.1f} s/query | 40 candidates |".format(tm["rerank_40_candidates_s"]))
L.append("| judge | {:.1f} s/query | evaluation only |".format(tm["judge_10_candidates_s"]))
L.append("| index, global | 84 s / 58 MB | ResNet18, 28,493 |")
L.append("| index, 2x2 regions | 241 s / 233 MB | single pass |")
L.append("| index, DINOv2-S | ~540 s / 84 MB | measured |")
L.append("")

L.append("## Table 6 — Judge calibration (334 candidates, 230 positives)")
L.append("")
L.append("| threshold | precision | recall | F1 |")
L.append("| --- | --- | --- | --- |")
for r in cal["table"]:
    L.append("| {} | {:.3f} | {:.3f} | {:.3f} |".format(r["t"], r["precision"], r["recall"], r["f1"]))
L.append("")

L.append("## Table 7 — Backbone sensitivity (E2, R@10)")
L.append("")
L.append("| ratio | condition | ResNet18 | DINOv2-S |")
L.append("| --- | --- | --- | --- |")
dcond = {(c["ratio"], c["bg"], c["low_res"]): c["R10"] for c in dino["conditions"]}
for r in ratios:
    for bg, low in [("gray", False), ("gray", True), ("clutter", False)]:
        L.append("| {:.2f} | {} | {:.2f} | {:.2f} |".format(
            r, bg + (", low-res" if low else ""), cond[(r, bg, low)], dcond[(r, bg, low)]))
L.append("")
L.append("Overall R@10: ResNet18 {:.3f}, DINOv2-S {:.3f}.".format(e2["R10"], dino["R10"]))
L.append("")

out = chr(10).join(L)
open(ROOT / "report" / "tables.md", "w").write(out)
print(out[:900])
