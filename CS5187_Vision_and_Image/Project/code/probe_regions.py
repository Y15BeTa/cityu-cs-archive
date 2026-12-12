"""E3-gallery (fast variant): multi-region pooling from one forward pass.

Instead of re-cropping four tiles and running four forwards, take the 7x7
feature map of the whole image and average-pool it into 2x2 regions.  Each
region is L2-normalised and the image score is the max cosine over regions.
This is the same "match a small object against a local region" idea at a
fraction of the cost.
"""
import json
import sys
import time

import numpy as np
import torch
from PIL import Image
from torch import nn
from torchvision import models

from common import OUT, ROOT, load_feats
from probe_tiles import TF, boot, judge, rerank, rrf

DATA = ROOT / "data" / "full"
TOPK = 40


def build_body():
    dev = torch.device("mps") if torch.backends.mps.is_available() else torch.device("cpu")
    m = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
    body = nn.Sequential(*list(m.children())[:-2])   # up to layer4, 7x7x512
    return body.eval().to(dev), dev


@torch.no_grad()
def region_scores(body, dev, paths, Q, owner, nq, bs=64):
    S = np.full((nq, len(paths)), -1.0, np.float32)
    t0 = time.time()
    for i in range(0, len(paths), bs):
        ims = []
        for p in paths[i:i + bs]:
            with Image.open(p) as im:
                ims.append(TF(im.convert("RGB")))
        x = torch.stack(ims).to(dev)
        feat = body(x)
        # MPS does not support 7x7 -> 2x2 adaptive pooling; use overlapping slices
        h, w = feat.shape[2], feat.shape[3]
        hs = [(0, min(h, h // 2 + 1)), (h // 2, h)]
        ws = [(0, min(w, w // 2 + 1)), (w // 2, w)]
        regs = [feat[:, :, a:b, c:d].mean(dim=(2, 3)) for a, b in hs for c, d in ws]
        reg = torch.nn.functional.normalize(torch.stack(regs, dim=1), dim=2).cpu().numpy()
        sims = np.einsum("bd,nkd->bnk", Q, reg).max(axis=2)
        n = len(ims)
        for b, q in enumerate(owner):
            np.maximum(S[q, i:i + n], sims[b], out=S[q, i:i + n])
        if (i // bs) % 50 == 0:
            print(f"  [regions] {i + n}/{len(paths)}  {time.time() - t0:.1f}s", flush=True)
    return S


def main():
    G, Q, gnames, qnames, owner, boxes = load_feats()
    nq = len(qnames)
    paths = [DATA / "gallery" / n for n in gnames]
    per_q = {q: [] for q in range(nq)}
    for b, q in zip(boxes, owner):
        per_q[q].append(b)
    from probe_tiles import rv
    q_gray = [[rv.load_image(DATA / "query" / qnames[q], tuple(int(v) for v in b))[0]
               for b in per_q[q]] for q in range(nq)]

    body, dev = build_body()
    t0 = time.time()
    Sr = region_scores(body, dev, paths, Q, owner, nq)
    print(f"[regions] done {time.time() - t0:.1f}s", flush=True)
    np.save(OUT / "scores_regions.npy", Sr)

    Sg = Q @ G.T
    Sg_full = np.full((nq, len(gnames)), -1.0, np.float32)
    for b, q in enumerate(owner):
        np.maximum(Sg_full[q], Sg[b], out=Sg_full[q])

    res = {k: [] for k in ["global", "regions", "fused"]}
    top1 = {k: [] for k in res}
    for q in range(nq):
        og = rerank(q, np.argsort(-Sg_full[q]), Sg_full, q_gray[q], gnames)
        orr = rerank(q, np.argsort(-Sr[q]), Sr, q_gray[q], gnames)
        of = rrf([og, orr], n=len(gnames))
        for k, o in [("global", og), ("regions", orr), ("fused", of)]:
            inls = judge(q, o, q_gray[q], gnames)
            res[k].append(float((np.array(inls) >= 8).mean()))
            top1[k].append(float(inls[0]))
        print(f"  Q{q+1:<2} {time.time() - t0:6.1f}s", flush=True)

    summary = {"n": nq, "methods": {}}
    for k in res:
        m, lo, hi = boot(res[k])
        summary["methods"][k] = {"rate8_mean": m, "rate8_ci95": [lo, hi],
                                 "top1_inliers_mean": float(np.mean(top1[k]))}
    for k in ["regions", "fused"]:
        d = np.array(res[k]) - np.array(res["global"])
        m, lo, hi = boot(d)
        summary["methods"][k]["delta_vs_global"] = m
        summary["methods"][k]["delta_ci95"] = [lo, hi]
    json.dump(summary, open(OUT / "regions_summary.json", "w"), indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
