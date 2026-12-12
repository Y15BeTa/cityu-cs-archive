"""E3-real: query framing (tight vs context) x late fusion, with a fixed judge.

Design
  method A  tight   : query crop = bbox,    gallery = global features (cached)
  method B  context : query crop = bbox*2,  gallery = global features
  method C  fused   : RRF of the two final rankings

Evaluation judge (same for all methods): SIFT+RANSAC inliers between the
*bbox (tight) crop* and each top-10 gallery image.  rate8 = fraction with >=8.
Keeping the judge fixed is what makes the numbers comparable.
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image
from torchvision import models, transforms

from common import A1, FEAT, OUT, ROOT, load_feats, load_ranklist

sys.path.insert(0, str(A1))
import run_verify as rv  # noqa: E402

FIG = ROOT / "figs"
FIG.mkdir(exist_ok=True)
DATA = ROOT / "data" / "full"
TOPK = 40
BETA, SAT, MIN_INL = 0.20, 20.0, 8


def build_model():
    dev = torch.device("mps") if torch.backends.mps.is_available() else torch.device("cpu")
    m = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
    m.fc = torch.nn.Identity()
    return m.eval().to(dev), dev


TF = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def expand_box(box, f, W, H):
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    nw, nh = w * f, h * f
    x0 = int(max(0, min(W - 1, cx - nw / 2)))
    y0 = int(max(0, min(H - 1, cy - nh / 2)))
    x1 = int(max(x0 + 1, min(W, cx + nw / 2)))
    y1 = int(max(y0 + 1, min(H, cy + nh / 2)))
    return (x0, y0, x1 - x0, y1 - y0)


@torch.no_grad()
def embed(model, dev, items, bs=32):
    out = []
    for i in range(0, len(items), bs):
        batch = []
        for path, box in items[i:i + bs]:
            with Image.open(path) as im:
                im = im.convert("RGB")
                if box is not None:
                    x, y, w, h = box
                    im = im.crop((x, y, x + w, y + h))
                batch.append(TF(im))
        x = torch.stack(batch).to(dev)
        out.append(model(x).float().cpu())
    f = torch.cat(out)
    return torch.nn.functional.normalize(f, dim=1).numpy()


def gather(items, owner, nq, G):
    S = np.full((nq, G.shape[0]), -1.0, np.float32)
    F = np.vstack(items) @ G.T
    for i, q in enumerate(owner):
        np.maximum(S[q], F[i], out=S[q])
    return S


def rerank(qi, order, S, q_gray, gnames, topk=TOPK):
    cand = order[:topk]
    bf = cv2.BFMatcher(cv2.NORM_L2)
    sift = rv.make_sift()
    scores = S[qi].copy()
    det = {}
    for j in cand:
        gj, _ = rv.load_image(DATA / "gallery" / gnames[int(j)])
        best = 0
        for gq in q_gray:
            inl, H, good, pts = rv.verify(sift, gq, gj, bf)
            best = max(best, inl)
        det[int(j)] = best
        if best > 0:
            scores[j] = float(S[qi, j]) + BETA * min(best / SAT, 1.0)
    return np.argsort(-scores), det


def judge_top10(qi, order, q_gray, gnames):
    bf = cv2.BFMatcher(cv2.NORM_L2)
    sift = rv.make_sift()
    inls = []
    for j in order[:10]:
        gj, _ = rv.load_image(DATA / "gallery" / gnames[int(j)])
        best = 0
        for gq in q_gray:
            inl, *_ = rv.verify(sift, gq, gj, bf)
            best = max(best, inl)
        inls.append(best)
    return inls


def rrf(orders, k=60):
    n = len(orders[0])
    score = np.zeros(n, np.float64)
    for o in orders:
        for r, j in enumerate(o):
            score[j] += 1.0 / (k + r + 1)
    return np.argsort(-score)


def main():
    G, Q, gnames, qnames, owner, boxes = load_feats()
    nq = len(qnames)
    model, dev = build_model()
    t0 = time.time()

    per_q = {q: [] for q in range(nq)}
    for b, q in zip(boxes, owner):
        per_q[q].append(b)

    # build query variants
    tight_items, ctx_items, q_tight_gray, q_ctx_gray = [], [], [], []
    for q, name in enumerate(qnames):
        p = DATA / "query" / name
        with Image.open(p) as im:
            W, H = im.size
        tl, cl = [], []
        for b in per_q[q]:
            tl.append((p, tuple(int(v) for v in b)))
            cl.append((p, expand_box(b, 2.0, W, H)))
        tight_items += tl
        ctx_items += cl
        q_tight_gray.append([rv.load_image(p, tuple(int(v) for v in b))[0] for b in per_q[q]])
        q_ctx_gray.append([rv.load_image(p, expand_box(b, 2.0, W, H))[0] for b in per_q[q]])
    print(f"[embed] {len(tight_items)} tight / {len(ctx_items)} context crops", flush=True)
    Ft = embed(model, dev, tight_items)
    Fc = embed(model, dev, ctx_items)
    St = gather(Ft, owner, nq, G)
    Sc = gather(Fc, owner, nq, G)
    print(f"[embed] {time.time()-t0:.1f}s", flush=True)

    # sanity: tight features should reproduce A1 stage-1 top-10
    rl1 = load_ranklist(FEAT / "rankList_resnet18.txt")
    ot = np.argsort(-St, axis=1)
    ok = sum(list(map(int, ot[q, :10])) == rl1[q][:10] for q in range(nq))
    print(f"[sanity] tight top-10 matches A1 stage-1: {ok}/{nq}", flush=True)

    res = {k: {"rate8": [], "inl": [], "top1": []} for k in ["tight", "context", "fused"]}
    orders = {}
    for q in range(nq):
        ot_q, _ = rerank(q, ot[q], St, q_tight_gray[q], gnames)
        oc_q, _ = rerank(q, np.argsort(-Sc[q]), Sc, q_ctx_gray[q], gnames)
        of_q = rrf([ot_q, oc_q])
        orders[q] = {"tight": ot_q, "context": oc_q, "fused": of_q}
        for k, o in orders[q].items():
            inls = judge_top10(q, o, q_tight_gray[q], gnames)
            res[k]["inl"].append(float(np.mean(inls)))
            res[k]["rate8"].append(float(np.mean(np.array(inls) >= MIN_INL)))
            res[k]["top1"].append(float(inls[0]))
        print(f"  Q{q+1:<2} done  {time.time()-t0:6.1f}s", flush=True)

    def boot(d, n=1000, seed=0):
        rng = np.random.default_rng(seed)
        d = np.asarray(d, float)
        ms = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(n)]
        return float(np.mean(d)), float(np.percentile(ms, 2.5)), float(np.percentile(ms, 97.5))

    summary = {"n": nq, "topk_rerank": TOPK, "beta": BETA, "sat": SAT,
               "sanity_stage1_top10": int(ok), "methods": {}}
    for k, v in res.items():
        m, lo, hi = boot(v["rate8"])
        summary["methods"][k] = {"rate8_mean": m, "rate8_ci95": [lo, hi],
                                 "mean_inliers_top10": float(np.mean(v["inl"])),
                                 "top1_inliers_mean": float(np.mean(v["top1"]))}
    for k in ["context", "fused"]:
        d = np.array(res[k]["rate8"]) - np.array(res["tight"]["rate8"])
        m, lo, hi = boot(d)
        summary["methods"][k]["delta_vs_tight"] = m
        summary["methods"][k]["delta_ci95"] = [lo, hi]

    json.dump(summary, open(OUT / "framing_summary.json", "w"), indent=2)
    with open(OUT / "framing_per_query.csv", "w") as f:
        f.write("q,tight_rate8,context_rate8,fused_rate8,tight_top1_inl,context_top1_inl,fused_top1_inl\n")
        for q in range(nq):
            f.write(f"{q+1}," + ",".join(str(round(res[k]['rate8'][q], 4)) for k in ["tight", "context", "fused"])
                    + "," + ",".join(str(int(res[k]['top1'][q])) for k in ["tight", "context", "fused"]) + "\n")
    print(json.dumps(summary, indent=2))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = ["tight", "context", "fused"]
    vals = [summary["methods"][k]["rate8_mean"] for k in ks]
    err = [[vals[i] - summary["methods"][k]["rate8_ci95"][0] for i, k in enumerate(ks)],
           [summary["methods"][k]["rate8_ci95"][1] - vals[i] for i, k in enumerate(ks)]]
    fig, ax = plt.subplots(figsize=(4.2, 3.2))
    ax.bar(ks, vals, yerr=err, capsize=4, color=["#4c72b0", "#dd8452", "#55a868"])
    ax.set_ylim(0, 1)
    ax.set_ylabel("rate8 (top-10, fixed judge)")
    for i, v in enumerate(vals):
        ax.text(i, v + 0.03, f"{v:.2f}", ha="center")
    fig.tight_layout()
    fig.savefig(FIG / "F3_framing_real.png", dpi=200)
    print("saved", FIG / "F3_framing_real.png")


if __name__ == "__main__":
    main()
