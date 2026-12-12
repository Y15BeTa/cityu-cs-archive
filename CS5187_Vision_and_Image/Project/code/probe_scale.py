"""E2: controlled scale benchmark (object-to-image ratio vs resolution).

For each query box we copy the object onto a 448px canvas at five height
fractions (10/20/35/50/70%) on two backgrounds (flat gray, real clutter),
and for each condition two resolution variants (native, or first downsampled
to 15% height).  Every composite is a positive for its query; the 28,493
gallery images are distractors.

Metrics: mAP over the 20 versions of the same object, plus per-condition
recall in top-10.  This isolates ratio from resolution with exact ground truth.
"""
import argparse
import json
import random
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torchvision import models, transforms

from common import FEAT, OUT, ROOT, load_feats

DATA = ROOT / "data" / "full"
FIG = ROOT / "figs"
E2DIR = ROOT / "data" / "e2"
RATIOS = [0.10, 0.20, 0.35, 0.50, 0.70]
CANVAS = 448
BGS = ["gray", "clutter"]


def build_model():
    dev = torch.device("mps") if torch.backends.mps.is_available() else torch.device("cpu")
    m = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
    m.fc = torch.nn.Identity()
    return m.eval().to(dev), dev


TF = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


@torch.no_grad()
def embed_paths(model, dev, paths, bs=32):
    out = []
    for i in range(0, len(paths), bs):
        ims = []
        for p in paths[i:i + bs]:
            with Image.open(p) as im:
                ims.append(TF(im.convert("RGB")))
        out.append(model(torch.stack(ims).to(dev)).float().cpu())
    f = torch.cat(out)
    return torch.nn.functional.normalize(f, dim=1).numpy()


def make_composite(obj, bg, ratio, low_res):
    canvas = bg.copy()
    cw, ch = canvas.size
    target_h = max(8, int(round(ratio * ch)))
    scale = target_h / obj.height
    target_w = max(1, int(round(obj.width * scale)))
    o = obj
    if low_res:                      # simulate a low-resolution observation
        small_h = max(6, int(round(target_h * 0.15)))
        small_w = max(1, int(round(target_w * 0.15)))
        o = o.resize((small_w, small_h), Image.BICUBIC)
    o = o.resize((target_w, target_h), Image.BICUBIC)
    x = (cw - target_w) // 2
    y = (ch - target_h) // 2
    canvas.paste(o, (x, y))
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--objects", type=int, default=50)
    args = ap.parse_args()

    G, Q, gnames, qnames, owner, boxes = load_feats()
    nq = len(qnames)
    per_q = {q: [] for q in range(nq)}
    for b, q in zip(boxes, owner):
        per_q[q].append(b)

    # pick a diverse clutter background per object
    rng = random.Random(0)
    bg_names = rng.sample(gnames, 60)

    E2DIR.mkdir(parents=True, exist_ok=True)
    for f in E2DIR.glob("*.jpg"):
        f.unlink()

    meta, paths, labels = [], [], []
    for q in range(min(args.objects, nq)):
        b = max(per_q[q], key=lambda z: z[2] * z[3])
        with Image.open(DATA / "query" / qnames[q]) as im:
            im = im.convert("RGB")
            x, y, w, h = [int(v) for v in b]
            obj = im.crop((x, y, x + w, y + h))
        for bg_kind in BGS:
            if bg_kind == "gray":
                bg = Image.new("RGB", (CANVAS, CANVAS), (128, 128, 128))
            else:
                with Image.open(DATA / "gallery" / bg_names[q]) as bim:
                    bim = bim.convert("RGB")
                    s = min(bim.size)
                    left = (bim.width - s) // 2
                    top = (bim.height - s) // 2
                    bg = bim.crop((left, top, left + s, top + s)).resize((CANVAS, CANVAS), Image.BICUBIC)
            for r in RATIOS:
                for low in (False, True):
                    name = f"q{q:02d}_{bg_kind}_r{int(r*100):02d}_{'low' if low else 'nat'}.jpg"
                    img = make_composite(obj, bg, r, low).resize((CANVAS, CANVAS), Image.BICUBIC)
                    img.save(E2DIR / name, quality=95)
                    paths.append(E2DIR / name)
                    labels.append(q)
                    meta.append({"file": name, "q": q, "bg": bg_kind, "ratio": r, "low_res": low})
    print(f"[e2] {len(paths)} composites", flush=True)

    model, dev = build_model()
    Fc = embed_paths(model, dev, paths)
    # index = the composites only.  Gallery images are excluded on purpose:
    # they contain the *real* instances of the same object, which would act as
    # unlabelled positives and swamp the controlled comparison.
    S = Q @ Fc.T

    labels = np.array(labels)
    n = min(args.objects, nq)
    box_of_q = {q: max(per_q[q], key=lambda z: z[2] * z[3]) for q in range(n)}
    box_idx = {q: boxes.index(box_of_q[q]) for q in box_of_q}

    ap_scores, ranks, per_cond = [], [], {}
    for q in range(n):
        rel = np.where(labels == q)[0]
        row = S[box_idx[q]]
        order = np.argsort(-row)
        pos = np.isin(order, rel)
        hits = np.cumsum(pos)
        prec = hits / (np.arange(len(order)) + 1)
        ap_scores.append(float((prec * pos).sum() / len(rel)))
        ranks += [int(np.where(order == j)[0][0]) for j in rel]
        for r in RATIOS:
            for bg in BGS:
                for low in (False, True):
                    j = [i for i, m in enumerate(meta)
                         if m["q"] == q and abs(m["ratio"] - r) < 1e-9
                         and m["bg"] == bg and m["low_res"] == low][0]
                    per_cond.setdefault((r, bg, low), []).append(
                        int(np.where(order == j)[0][0]))

    summary = {"n_objects": n, "n_composites": len(paths),
               "mAP_mean": float(np.mean(ap_scores)),
               "R1": float(np.mean(np.array(ranks) < 1)),
               "R10": float(np.mean(np.array(ranks) < 10)),
               "conditions": []}
    for (r, bg, low), rs in sorted(per_cond.items()):
        rs = np.array(rs)
        summary["conditions"].append({"ratio": r, "bg": bg, "low_res": low,
                                      "median_rank": float(np.median(rs)),
                                      "R1": float((rs < 1).mean()),
                                      "R10": float((rs < 10).mean())})
    json.dump(summary, open(OUT / "scale_summary.json", "w"), indent=2)
    print(json.dumps({k: v for k, v in summary.items() if k != "conditions"}, indent=2))
    for c in summary["conditions"]:
        print(c)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(4.8, 3.4))
    for bg, ls in [("gray", "-"), ("clutter", "--")]:
        for low, color in [(False, "#4c72b0"), (True, "#c44e52")]:
            ys = []
            for r in RATIOS:
                c = [x for x in summary["conditions"] if x["ratio"] == r
                     and x["bg"] == bg and x["low_res"] == low][0]
                ys.append(c["R10"])
            ax.plot(RATIOS, ys, ls, marker="o", color=color,
                    label=f"{'low-res' if low else 'native'} / {bg}")
    ax.set_xlabel("object height / image height")
    ax.set_ylabel("R@10 (within composites)")
    ax.set_ylim(0, 1.02)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(FIG / "F2_scale_benchmark.png", dpi=200)
    print("saved", FIG / "F2_scale_benchmark.png")


if __name__ == "__main__":
    main()
