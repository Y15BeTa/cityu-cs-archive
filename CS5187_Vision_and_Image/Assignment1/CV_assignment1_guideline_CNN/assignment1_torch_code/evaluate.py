"""用一种「与两种方法都无关」的裁判来量化对比排序质量。

裁判 = SIFT + RANSAC 内点数
    它不是方法 A 的产出（方法 A 的排序来自 resnet18 余弦 + 加分），
    也不是方法 B 的任何东西 —— 它是一个独立的几何一致性度量。
    所以可以拿来给任意一份 rankList 打分。

指标：
    mean_inliers   top-K 命中图与 query 的平均内点数（越大越像同一实例）
    rate>=8        top-K 里内点 ≥8 的比例（实测负样本只有 4/50 能到 8）
    rate>=12       top-K 里内点 ≥12 的比例（负样本 2/50）

用法：
    python evaluate.py --features ./features_full
    python evaluate.py --features ./features_full --ranklist ./features_full/rankList_verified.txt
    python evaluate.py --features ./features_hsv_lbp
"""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from run_verify import load_image, make_sift, verify

cv2.setNumThreads(4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", required=True)
    ap.add_argument("--data", default="../../data_full")
    ap.add_argument("--ranklist", default=None)
    ap.add_argument("--topk", type=int, default=10)
    ap.add_argument("--name", default=None, help="报告里的方法名")
    args = ap.parse_args()

    feat, data = Path(args.features), Path(args.data)
    G = np.load(feat / "gallery_feats.npy")
    Q = np.load(feat / "query_feats.npy")
    gnames = json.load(open(feat / "gallery_names.json"))
    qnames = json.load(open(feat / "query_names.json"))
    owner = json.load(open(feat / "query_owner.json"))
    boxes = json.load(open(feat / "query_boxes.json"))
    nq = len(qnames)

    sb = Q @ G.T
    S = np.full((nq, len(gnames)), -1.0, np.float32)
    for i, qi in enumerate(owner):
        np.maximum(S[qi], sb[i], out=S[qi])
    order = np.argsort(-S, axis=1)

    if args.ranklist:
        n2i = {n: i for i, n in enumerate(gnames)}
        rl = []
        for line in Path(args.ranklist).read_text().strip().splitlines()[:nq]:
            rl.append([n2i[p + ".jpg"] if p + ".jpg" in n2i else n2i[p]
                       for p in line.split(":", 1)[1].split()])
        if len(rl) == nq:
            order = np.array([r[: len(gnames)] for r in rl])

    sift = make_sift()
    bf = cv2.BFMatcher(cv2.NORM_L2)
    all_inl = []
    for qi in range(nq):
        rows = [i for i, o in enumerate(owner) if o == qi]
        gq = [load_image(data / "query" / qnames[qi], boxes[i])[0] for i in rows]
        inls = []
        for j in order[qi][: args.topk]:
            gj, _ = load_image(data / "gallery" / gnames[int(j)])
            inls.append(max(verify(sift, g_, gj, bf)[0] for g_ in gq))
        all_inl.append(inls)
        if (qi + 1) % 10 == 0:
            print(f"  {qi+1}/{nq}", flush=True)

    A = np.array(all_inl)
    name = args.name or feat.name + ("+verified" if args.ranklist else "")
    print(f"\n=== {name}  (top-{args.topk}) ===")
    print(f"  平均内点      : {A.mean():6.2f}")
    print(f"  中位数内点    : {np.median(A):6.1f}")
    print(f"  ≥8 内点比例   : {(A >= 8).mean():6.1%}")
    print(f"  ≥12 内点比例  : {(A >= 12).mean():6.1%}")
    print(f"  完全无匹配比例: {(A == 0).mean():6.1%}")
    print(f"  （逐 query 的内点中位数: {np.median([np.median(r) for r in all_inl]):.0f}）")

    json.dump({"name": name, "topk": args.topk,
               "mean": float(A.mean()), "median": float(np.median(A)),
               "rate8": float((A >= 8).mean()), "rate12": float((A >= 12).mean()),
               "zero": float((A == 0).mean()), "per_query": all_inl},
              open(feat / f"eval_{name.replace('/', '_')}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
