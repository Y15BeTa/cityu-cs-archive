"""E1: real-data diagnosis (object-to-image ratio, texture, outcome).

Needs the extracted dataset: <data>/query/*.jpg + <data>/gallery (gallery only used later).
Uses A1 cached boxes and the RANSAC-judge inlier table as the outcome proxy.

Outputs
  out/query_metrics.csv
  out/e1_summary.json
  figs/F1_rq_vs_outcome.png
"""
import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.stats import spearmanr

from common import OUT, ROOT, load_feats, load_eval

FIG = ROOT / "figs"
FIG.mkdir(exist_ok=True)


def sift_kp(gray, contrast=0.02):
    sift = cv2.SIFT_create(nfeatures=1500, contrastThreshold=contrast)
    return sift.detect(gray, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "full"))
    args = ap.parse_args()
    data = Path(args.data)
    qdir = data / "query"

    G, Q, gnames, qnames, owner, boxes = load_feats()
    ev = load_eval()
    pq = np.array(ev["per_query"], dtype=float)

    # group boxes by query
    per_q = {q: [] for q in range(len(qnames))}
    for b, q in zip(boxes, owner):
        per_q[q].append(b)

    rows = []
    for q, name in enumerate(qnames):
        img = cv2.imread(str(qdir / name))
        if img is None:
            raise SystemExit(f"cannot read {qdir / name}")
        h, w = img.shape[:2]
        bs = per_q[q]
        # primary instance = largest box
        x, y, bw, bh = max(bs, key=lambda b: b[2] * b[3])
        r_q = (bw * bh) / float(w * h)
        crop = img[max(0, y):y + bh, max(0, x):x + bw]
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        kps = sift_kp(gray)
        mp = (crop.shape[0] * crop.shape[1]) / 1e6
        texture = len(kps) / mp if mp > 0 else 0.0
        # background clutter: canny edge density outside the box
        mask = np.ones((h, w), np.uint8)
        mask[max(0, y):y + bh, max(0, x):x + bw] = 0
        edges = cv2.Canny(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 100, 200)
        bg = edges[mask > 0]
        clutter = float((bg > 0).mean()) if bg.size else 0.0

        rows.append({
            "q": q + 1,
            "name": name,
            "img_w": w, "img_h": h,
            "box_w": bw, "box_h": bh,
            "r_q": r_q,
            "n_boxes": len(bs),
            "texture_kp_per_mp": texture,
            "bg_edge_density": clutter,
            "top1_inliers": float(pq[q, 0]),
            "mean_inliers_top10": float(pq[q].mean()),
            "rate8_top10": float((pq[q] >= 8).mean()),
        })

    out_csv = OUT / "query_metrics.csv"
    with open(out_csv, "w", newline="") as f:
        wtr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wtr.writeheader()
        wtr.writerows(rows)

    r_q = np.array([r["r_q"] for r in rows])
    tex = np.array([r["texture_kp_per_mp"] for r in rows])
    clut = np.array([r["bg_edge_density"] for r in rows])
    rate8 = np.array([r["rate8_top10"] for r in rows])
    top1 = np.array([r["top1_inliers"] for r in rows])
    meanin = np.array([r["mean_inliers_top10"] for r in rows])
    area = np.array([r["img_w"] * r["img_h"] for r in rows])

    def sp(a, b):
        rho, p = spearmanr(a, b)
        return {"rho": float(rho), "p": float(p)}

    summary = {
        "n": len(rows),
        "r_q": {"mean": float(r_q.mean()), "median": float(np.median(r_q)),
                "min": float(r_q.min()), "max": float(r_q.max())},
        "spearman": {
            "r_q_vs_rate8": sp(r_q, rate8),
            "r_q_vs_top1_inliers": sp(r_q, top1),
            "r_q_vs_mean_inliers": sp(r_q, meanin),
            "texture_vs_rate8": sp(tex, rate8),
            "clutter_vs_rate8": sp(clut, rate8),
            "r_q_vs_image_area": sp(r_q, area),
        },
        "tertiles": {},
    }
    # tertiles by r_q
    order = np.argsort(r_q)
    for i, label in enumerate(["low", "mid", "high"]):
        idx = order[i * len(order) // 3:(i + 1) * len(order) // 3]
        summary["tertiles"][label] = {
            "n": int(len(idx)),
            "r_q_mean": float(r_q[idx].mean()),
            "rate8_mean": float(rate8[idx].mean()),
            "top1_inliers_mean": float(top1[idx].mean()),
        }
    json.dump(summary, open(OUT / "e1_summary.json", "w"), indent=2)
    print(json.dumps(summary, indent=2))

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
        ax[0].scatter(r_q, rate8, s=22, alpha=0.8)
        ax[0].set_xlabel("query object-to-image ratio  r_q")
        ax[0].set_ylabel("fraction of top-10 with >=8 inliers")
        ax[0].set_title("Real data (50 queries)")
        labs = ["low", "mid", "high"]
        vals = [summary["tertiles"][k]["rate8_mean"] for k in labs]
        ax[1].bar(labs, vals, color="#4c72b0")
        ax[1].set_ylim(0, 1)
        ax[1].set_ylabel("mean rate8")
        ax[1].set_title("r_q tertiles")
        for i, v in enumerate(vals):
            ax[1].text(i, v + 0.02, f"{v:.2f}", ha="center")
        fig.tight_layout()
        fig.savefig(FIG / "F1_rq_vs_outcome.png", dpi=200)
        print("saved", FIG / "F1_rq_vs_outcome.png")
    except Exception as e:
        print("plot skipped:", e)


if __name__ == "__main__":
    main()
