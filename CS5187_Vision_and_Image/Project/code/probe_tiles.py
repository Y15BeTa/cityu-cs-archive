"""E3-gallery: does 2x2 tiling of gallery images help small instances?

Configs (query crop is always the bbox crop; judge is always the bbox crop):
  global : cached whole-image ResNet18 features
  tiled  : max cosine over four quadrant tiles per gallery image
  fused  : RRF of the two final rankings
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
DATA = ROOT / "data" / "full"
TOPK = 40
BETA, SAT, MIN_INL = 0.20, 20.0, 8


def build_model():
    dev = torch.device("mps") if torch.backends.mps.is_available() else torch.device("cpu")
    m = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
    m.fc = torch.nn.Identity()
    return m.eval().to(dev), dev


TF = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def tiles_of(im):
    W, H = im.size
    hw, hh = W // 2, H // 2
    boxes = [(0, 0, hw, hh), (hw, 0, W, hh), (0, hh, hw, H), (hw, hh, W, H)]
    return [TF(im.crop(b)) for b in boxes]


@torch.no_grad()
def tiled_scores(model, dev, paths, Q, owner, nq, bs=48):
    S = np.full((nq, len(paths)), -1.0, np.float32)
    t0 = time.time()
    for i in range(0, len(paths), bs):
        ims = []
        for p in paths[i:i + bs]:
            with Image.open(p) as im:
                ims += tiles_of(im.convert("RGB"))
        x = torch.stack(ims).to(dev)
        f = torch.nn.functional.normalize(model(x).float().cpu(), dim=1).numpy()
        n = len(ims) // 4
        f = f.reshape(n, 4, -1)
        sims = np.einsum("bd,nkd->bnk", Q, f).max(axis=2)   # (nbox, n)
        for b, q in enumerate(owner):
            np.maximum(S[q, i:i + n], sims[b], out=S[q, i:i + n])
        if (i // bs) % 20 == 0:
            print(f"  [tiles] {i + n}/{len(paths)}  {time.time() - t0:.1f}s", flush=True)
    return S


def rerank(qi, order, S, q_gray, gnames, topk=TOPK):
    bf = cv2.BFMatcher(cv2.NORM_L2)
    sift = rv.make_sift()
    scores = S[qi].copy()
    for j in order[:topk]:
        gj, _ = rv.load_image(DATA / "gallery" / gnames[int(j)])
        best = 0
        for gq in q_gray:
            inl, *_ = rv.verify(sift, gq, gj, bf)
            best = max(best, inl)
        if best > 0:
            scores[j] = float(S[qi, j]) + BETA * min(best / SAT, 1.0)
    return np.argsort(-scores)


def judge(qi, order, q_gray, gnames):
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


def rrf(orders, k=60, n=None):
    score = np.zeros(n, np.float64)
    for o in orders:
        for r, j in enumerate(o):
            score[j] += 1.0 / (k + r + 1)
    return np.argsort(-score)


def boot(d, n=1000, seed=0):
    rng = np.random.default_rng(seed)
    d = np.asarray(d, float)
    ms = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return float(d.mean()), float(np.percentile(ms, 2.5)), float(np.percentile(ms, 97.5))


def main():
    G, Q, gnames, qnames, owner, boxes = load_feats()
    nq = len(qnames)
    paths = [DATA / "gallery" / n for n in gnames]
    per_q = {q: [] for q in range(nq)}
    for b, q in zip(boxes, owner):
        per_q[q].append(b)
    q_gray = [[rv.load_image(DATA / "query" / qnames[q], tuple(int(v) for v in b))[0]
               for b in per_q[q]] for q in range(nq)]

    model, dev = build_model()
    t0 = time.time()
    St = tiled_scores(model, dev, paths, Q, owner, nq)
    np.save(OUT / "scores_tiled.npy", St)
    print(f"[tiles] done {time.time() - t0:.1f}s", flush=True)

    Sg = Q @ G.T
    Sg_full = np.full((nq, len(gnames)), -1.0, np.float32)
    for b, q in enumerate(owner):
        np.maximum(Sg_full[q], Sg[b], out=Sg_full[q])

    res = {k: [] for k in ["global", "tiled", "fused"]}
    top1 = {k: [] for k in ["global", "tiled", "fused"]}
    for q in range(nq):
        og = rerank(q, np.argsort(-Sg_full[q]), Sg_full, q_gray[q], gnames)
        ot = rerank(q, np.argsort(-St[q]), St, q_gray[q], gnames)
        of = rrf([og, ot], n=len(gnames))
        for k, o in [("global", og), ("tiled", ot), ("fused", of)]:
            inls = judge(q, o, q_gray[q], gnames)
            res[k].append(float((np.array(inls) >= MIN_INL).mean()))
            top1[k].append(float(inls[0]))
        print(f"  Q{q+1:<2} {time.time() - t0:6.1f}s", flush=True)

    summary = {"n": nq, "topk_rerank": TOPK, "methods": {}}
    for k in res:
        m, lo, hi = boot(res[k])
        summary["methods"][k] = {"rate8_mean": m, "rate8_ci95": [lo, hi],
                                 "top1_inliers_mean": float(np.mean(top1[k]))}
    for k in ["tiled", "fused"]:
        d = np.array(res[k]) - np.array(res["global"])
        m, lo, hi = boot(d)
        summary["methods"][k]["delta_vs_global"] = m
        summary["methods"][k]["delta_ci95"] = [lo, hi]
    json.dump(summary, open(OUT / "tiles_summary.json", "w"), indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
