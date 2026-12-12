"""Draw two illustrative retrieval cases from the existing audited rankings."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from common import ROOT, OUT, load_feats, sim_matrix


def main():
    gallery, query, gnames, qnames, owners, boxes = load_feats()
    scores = sim_matrix(query, gallery, owners, len(qnames))
    regional = np.load(OUT / "scores_regions.npy")
    pools = json.loads((OUT / "audit/pool.json").read_text())
    labels = json.loads((OUT / "audit_labels.json").read_text())
    data = ROOT / "data/full"
    cases = [(46, 5, 11), (36, 2, 11)]
    fig = plt.figure(figsize=(9.0, 5.8))
    gs = fig.add_gridspec(2, 3, left=.025, right=.975, top=.89,
                          bottom=.06, hspace=.56, wspace=.14)
    evidence = []
    for row, (number, global_idx, region_idx) in enumerate(cases):
        q = number - 1
        key = f"Q{number}"
        global_top = np.argsort(-scores[q])[:10].tolist()
        region_top = np.argsort(-regional[q])[:10].tolist()
        pool = pools[key]
        assert pool == list(dict.fromkeys(global_top + region_top))
        positive = {pool[i - 1] for i in labels[key]["pos"]}
        hits_g = sum(g in positive for g in global_top)
        hits_r = sum(g in positive for g in region_top)
        bbox = max([b for o, b in zip(owners, boxes) if o == q],
                   key=lambda b: b[2] * b[3])
        x, y, w, h = map(int, bbox)
        with Image.open(data / "query" / qnames[q]) as im:
            query_image = im.convert("RGB").crop((x, y, x + w, y + h))
        selected = [pool[global_idx - 1], pool[region_idx - 1]]
        assert selected[0] in global_top and selected[0] not in region_top
        assert selected[1] in region_top and selected[1] not in global_top
        g_rank = global_top.index(selected[0]) + 1
        r_rank = region_top.index(selected[1]) + 1
        verdicts = [g in positive for g in selected]
        images = [query_image]
        for gid in selected:
            with Image.open(data / "gallery" / gnames[gid]) as im:
                images.append(im.convert("RGB"))
        titles = [f"Query Q{number}",
                  f"Global-only, rank {g_rank}",
                  f"Region-only, rank {r_rank}"]
        for col, (im, title) in enumerate(zip(images, titles)):
            ax = fig.add_subplot(gs[row, col])
            ax.imshow(im)
            ax.set_axis_off()
            ax.set_title(title, fontsize=11, pad=5)
            if col:
                relevant = verdicts[col - 1]
                ax.text(.5, -.09, "Relevant" if relevant else "Not relevant",
                        transform=ax.transAxes, ha="center", va="top", fontsize=11,
                        color="#287342" if relevant else "#a33030", weight="bold")
        label = "(a) Improvement" if row == 0 else "(b) Regression"
        y_text = .97 if row == 0 else .46
        fig.text(.025, y_text,
                 f"{label}: Q{number}, P@10 {hits_g / 10:.1f} to {hits_r / 10:.1f}",
                 fontsize=12, weight="bold", va="top")
        evidence.append({"query": key, "global_hits": hits_g, "regional_hits": hits_r,
                         "selected_pool_indices": [global_idx, region_idx],
                         "selected_gallery_ids": selected,
                         "selected_filenames": [gnames[g] for g in selected],
                         "selected_relevance": verdicts,
                         "selected_ranks": [g_rank, r_rank],
                         "pool_matches_recomputed": True})
    destination = ROOT / "report/figs/F7_qualitative.png"
    fig.savefig(destination, dpi=240, facecolor="white")
    plt.close(fig)
    receipt = ROOT / ".slides-build/qualitative-20261122/case-evidence.json"
    receipt.write_text(json.dumps({"cases": evidence,
                                  "labels_changed": False,
                                  "selection": "Illustrative opposite-direction cases; not representative sampling."}, indent=2))
    print(destination)
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
