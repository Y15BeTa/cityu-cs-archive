"""Report figures: benchmark grid, per-query delta, pipeline sketch."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from common import OUT, ROOT

FIG = ROOT / "figs"
E2 = ROOT / "data" / "e2"


def grid():
    q = 24
    ratios = [10, 20, 35, 50, 70]
    fig, axes = plt.subplots(2, 5, figsize=(9, 4.0))
    for r, bg in enumerate(["gray", "clutter"]):
        for c, rr in enumerate(ratios):
            p = E2 / f"q{q:02d}_{bg}_r{rr}_nat.jpg"
            im = Image.open(p)
            axes[r, c].imshow(im)
            axes[r, c].axis("off")
            if r == 0:
                axes[r, c].set_title(f"{rr/100:.2f}", fontsize=9)
        axes[r, 0].text(-0.12, 0.5, "gray" if r == 0 else "clutter", rotation=90,
                        va="center", ha="right", transform=axes[r, 0].transAxes, fontsize=9)
    fig.suptitle("Object height / image height", fontsize=9, y=0.98)
    fig.tight_layout(rect=[0.03, 0, 1, 0.95])
    fig.savefig(FIG / "F5_benchmark_grid.png", dpi=200)
    print("F5 ok")


def delta():
    rows = json.load(open(OUT / "audit_eval.json"))["rows"]
    d = [r["regions"]["hits"] - r["global"]["hits"] for r in rows]
    order = np.argsort(d)
    vals = [d[i] for i in order]
    fig, ax = plt.subplots(figsize=(6.4, 2.4))
    colors = ["#c44e52" if v < 0 else ("#55a868" if v > 0 else "#bbbbbb") for v in vals]
    ax.bar(range(len(vals)), vals, color=colors, width=0.8)
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xlabel("query (sorted by $\\Delta$ hits)")
    ax.set_ylabel("$\\Delta$ hits in top-10")
    ax.set_xticks([])
    ax.text(0.01, 0.95, f"better {sum(v>0 for v in vals)} / worse {sum(v<0 for v in vals)} / tie {sum(v==0 for v in vals)}",
            transform=ax.transAxes, ha="left", va="top", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "F6_delta_per_query.png", dpi=200)
    print("F6 ok")


def pipeline():
    fig, ax = plt.subplots(figsize=(9, 2.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 3); ax.axis("off")

    def box(x, y, w, h, text, fc="#eef2f7"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03",
                                    fc=fc, ec="#4c72b0", lw=1))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8)

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                     mutation_scale=9, lw=1, color="#333"))

    box(0.05, 1.95, 1.45, 0.65, "query image\n+ bbox")
    box(1.75, 1.95, 1.35, 0.65, "crop\n(tight / 2x)")
    box(3.35, 1.95, 1.45, 0.65, "ResNet18\n512-d", fc="#fdf2e9")
    box(5.05, 1.95, 1.45, 0.65, "cosine\ntop-40")
    box(6.75, 1.95, 1.55, 0.65, "SIFT+RANSAC\nre-rank", fc="#eaf5ea")
    box(8.55, 1.95, 1.35, 0.65, "top-10", fc="#f6f6f6")

    box(0.05, 0.5, 1.45, 0.65, "gallery\n28,493")
    box(1.75, 0.5, 1.35, 0.65, "global / 2x2\nregions", fc="#fdf2e9")
    box(3.35, 0.5, 1.45, 0.65, "feature index\n(512-d)", fc="#fdf2e9")

    for x1, x2 in [(1.5, 1.75), (3.1, 3.35), (4.8, 5.05), (6.5, 6.75), (8.3, 8.55)]:
        arrow(x1, 2.275, x2, 2.275)
    arrow(1.5, 0.825, 1.75, 0.825)
    arrow(3.1, 0.825, 3.35, 0.825)
    arrow(4.8, 1.15, 5.6, 1.92)
    fig.tight_layout()
    fig.savefig(FIG / "F0_pipeline.png", dpi=200)
    print("F0 ok")


if __name__ == "__main__":
    grid(); delta(); pipeline()
