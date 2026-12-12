"""B: DINOv2-S/14 backbone, global vs 2x2 region pooling.

Evaluates (1) the real 50-query set with the same SIFT judge and (2) the
controlled scale benchmark (exact GT) built for E2.
"""
import argparse
import json
import re
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torchvision import transforms

from common import OUT, ROOT, load_feats
from probe_tiles import boot, judge, rerank, rrf

DATA = ROOT / "data" / "full"
FIG = ROOT / "figs"
TOPK = 40

TF = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def load_model():
    dev = torch.device("mps") if torch.backends.mps.is_available() else torch.device("cpu")
    m = torch.hub.load("facebookresearch/dinov2", "dinov2_vits14")
    return m.eval().to(dev), dev


@torch.no_grad()
def embed(model, dev, paths, boxes=None, bs=32, want_regions=False):
    cls_out, reg_out = [], []
    t0 = time.time()
    for i in range(0, len(paths), bs):
        ims = []
        for k, p in enumerate(paths[i:i + bs]):
            with Image.open(p) as im:
                im = im.convert("RGB")
                if boxes is not None and boxes[i + k] is not None:
                    x, y, w, h = boxes[i + k]
                    im = im.crop((x, y, x + w, y + h))
                ims.append(TF(im))
        x = torch.stack(ims).to(dev)
        out = model.forward_features(x)
        cls_out.append(torch.nn.functional.normalize(out["x_norm_clstoken"], dim=1).cpu())
        if want_regions:
            tok = out["x_norm_patchtokens"]          # (n, 256, 384)
            n, npatch, d = tok.shape
            g = int(npatch ** 0.5)
            tok = tok.reshape(n, g, g, d)
            h = g // 2
            quads = [tok[:, :h, :h], tok[:, :h, h:], tok[:, h:, :h], tok[:, h:, h:]]
            q = torch.stack([t.mean(dim=(1, 2)) for t in quads], dim=1)
            reg_out.append(torch.nn.functional.normalize(q, dim=2).cpu())
        if (i // bs) % 50 == 0:
            print(f"  [dino] {i + len(ims)}/{len(paths)} {time.time() - t0:.1f}s", flush=True)
    return torch.cat(cls_out).numpy(), (torch.cat(reg_out).numpy() if want_regions else None)


def eval_real(model, dev):
    G, Q, gnames, qnames, owner, boxes = load_feats()
    nq = len(qnames)
    per_q = {q: [] for q in range(nq)}
    for b, q in zip(boxes, owner):
        per_q[q].append(b)
    paths = [DATA / "gallery" / n for n in gnames]
    t0 = time.time()
    cache_f, cache_r = OUT / "dino_gallery_cls.npy", OUT / "dino_gallery_reg.npy"
    if cache_f.exists() and cache_r.exists():
        Fg, Rg = np.load(cache_f), np.load(cache_r)
        print(f"[dino] gallery cached {Fg.shape}", flush=True)
    else:
        Fg, Rg = embed(model, dev, paths, want_regions=True)
        np.save(cache_f, Fg)
        np.save(cache_r, Rg)
        print(f"[dino] gallery {Fg.shape} in {time.time() - t0:.1f}s", flush=True)

    qpaths, qboxes = [], []
    for q in range(nq):
        for b in per_q[q]:
            qpaths.append(DATA / "query" / qnames[q])
            qboxes.append(tuple(int(v) for v in b))
    Fq, Rq = embed(model, dev, qpaths, boxes=qboxes, want_regions=True)

    def gather(F, nq, owner, dim):
        S = np.full((nq, len(paths)), -1.0, np.float32)
        sims = F @ Fg.T if dim == "cls" else None
        if dim == "cls":
            for i, q in enumerate(owner):
                np.maximum(S[q], sims[i], out=S[q])
        else:
            sims = np.einsum("bkd,nkd->bnk", F, Rg).max(axis=2)
            for i, q in enumerate(owner):
                np.maximum(S[q], sims[i], out=S[q])
        return S

    Sg = gather(Fq, nq, owner, "cls")
    Sr = gather(Rq, nq, owner, "reg")

    from probe_tiles import rv
    q_gray = [[rv.load_image(DATA / "query" / qnames[q], tuple(int(v) for v in b))[0]
               for b in per_q[q]] for q in range(nq)]

    res = {k: [] for k in ["dino_global", "dino_regions", "dino_fused"]}
    top1 = {k: [] for k in res}
    for q in range(nq):
        og = rerank(q, np.argsort(-Sg[q]), Sg, q_gray[q], gnames)
        orr = rerank(q, np.argsort(-Sr[q]), Sr, q_gray[q], gnames)
        of = rrf([og, orr], n=len(gnames))
        for k, o in [("dino_global", og), ("dino_regions", orr), ("dino_fused", of)]:
            inls = judge(q, o, q_gray[q], gnames)
            res[k].append(float((np.array(inls) >= 8).mean()))
            top1[k].append(float(inls[0]))
        print(f"  Q{q+1:<2} {time.time() - t0:6.1f}s", flush=True)

    summary = {}
    for k in res:
        m, lo, hi = boot(res[k])
        summary[k] = {"rate8_mean": m, "rate8_ci95": [lo, hi],
                      "top1_inliers_mean": float(np.mean(top1[k]))}
    for k in ["dino_regions", "dino_fused"]:
        d = np.array(res[k]) - np.array(res["dino_global"])
        m, lo, hi = boot(d)
        summary[k]["delta_vs_global"] = m
        summary[k]["delta_ci95"] = [lo, hi]
    json.dump(summary, open(OUT / "dino_real_summary.json", "w"), indent=2)
    print(json.dumps(summary, indent=2))
    return summary


def eval_e2(model, dev):
    files = sorted((ROOT / "data" / "e2").glob("*.jpg"))
    meta = []
    for p in files:
        m = re.match(r"q(\d+)_(gray|clutter)_r(\d+)_(nat|low)", p.stem)
        meta.append({"q": int(m.group(1)), "bg": m.group(2),
                     "ratio": int(m.group(3)) / 100.0, "low": m.group(4) == "low"})
    paths = [str(p) for p in files]
    Fc, _ = embed(model, dev, paths)
    G, Q, gnames, qnames, owner, boxes = load_feats()
    # query = bbox crop of the same object
    per_q = {q: [] for q in range(len(qnames))}
    for b, q in zip(boxes, owner):
        per_q[q].append(b)
    qfiles, qb = [], []
    for q in range(50):
        qfiles.append(DATA / "query" / qnames[q])
        qb.append(max(per_q[q], key=lambda z: z[2] * z[3]))
    Qf, _ = embed(model, dev, qfiles, boxes=[tuple(int(v) for v in b) for b in qb])
    S = Qf @ Fc.T
    labels = np.array([m["q"] for m in meta])
    ranks, cond = [], {}
    for q in range(50):
        rel = np.where(labels == q)[0]
        order = np.argsort(-S[q])
        ranks += [int(np.where(order == j)[0][0]) for j in rel]
        for i in rel:
            key = (meta[i]["ratio"], meta[i]["bg"], meta[i]["low"])
            cond.setdefault(key, []).append(int(np.where(order == i)[0][0]))
    out = {"R1": float(np.mean(np.array(ranks) < 1)), "R10": float(np.mean(np.array(ranks) < 10)),
           "conditions": [{"ratio": k[0], "bg": k[1], "low_res": k[2],
                           "R10": float((np.array(v) < 10).mean())} for k, v in sorted(cond.items())]}
    json.dump(out, open(OUT / "dino_e2_summary.json", "w"), indent=2)
    print(json.dumps({k: v for k, v in out.items() if k != "conditions"}, indent=2))
    for c in out["conditions"]:
        print(c)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="both", choices=["real", "e2", "both"])
    args = ap.parse_args()
    model, dev = load_model()
    if args.mode in ("real", "both"):
        eval_real(model, dev)
    if args.mode in ("e2", "both"):
        eval_e2(model, dev)


if __name__ == "__main__":
    main()
