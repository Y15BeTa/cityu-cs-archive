"""CS5187 Assignment 1 — 方法 B：SIFT + Bag-of-Words（视觉词袋）

为什么换掉 HSV+LBP
------------------
颜色/纹理全局直方图只统计"整张图的颜色分布"，而 query 是实例特写、gallery 是整张场景，
两者背景完全不同 → 几乎必然失配（实测只比随机高 1.4 倍）。
BoW 改用**局部关键点的视觉词频**，对尺度/旋转/背景变化鲁棒得多，是实例检索的经典传统方法。

流程
----
  ① 采样一批图，提 RootSIFT 描述子 → MiniBatchKMeans 聚成 K 个"视觉词"（词典）
  ② 每张图：提 SIFT 关键点 → 每个描述子归到最近的视觉词 → 得到 K 维词频直方图
  ③ tf-idf 加权 + L2 归一化 → 余弦相似度检索

用法：
    python run_bow.py --data ../../data_full --out ./features_bow --vocab-size 512
    python run_bow.py --data ../../data_full --out ./features_bow --limit 200   # 冒烟
"""

import argparse
import json
import time
from pathlib import Path
from multiprocessing import Pool

import cv2
import numpy as np
from PIL import Image
from sklearn.cluster import MiniBatchKMeans

cv2.setNumThreads(1)

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
MAX_SIDE = 480
NFEAT = 600                      # 每张图最多取多少个关键点

_VOCAB = None                    # 每个 worker 里的一份词典


def _init_worker(vocab):
    global _VOCAB
    _VOCAB = vocab


def read_gray(path, box=None):
    with Image.open(path) as im:
        im = im.convert("RGB")
        if box is not None:
            x, y, w, h = box
            W, H = im.size
            x0, y0 = max(0, min(int(x), W - 1)), max(0, min(int(y), H - 1))
            x1 = min(W, x0 + max(1, int(w)))
            y1 = min(H, y0 + max(1, int(h)))
            im = im.crop((x0, y0, x1, y1))
        s = min(1.0, MAX_SIDE / max(im.size))
        if s < 1.0:
            im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
        return np.asarray(im.convert("L"))


def rootsift(gray):
    """RootSIFT：L1 归一化后开根号，比原始 SIFT 更好用。"""
    sift = cv2.SIFT_create(nfeatures=NFEAT)
    kp, des = sift.detectAndCompute(gray, None)
    if des is None or len(des) < 4:
        return None
    des = des.astype(np.float32)
    des /= (des.sum(axis=1, keepdims=True) + 1e-7)
    return np.sqrt(des)


def encode(item):
    """返回该图在词典上的词频直方图（K 维，未归一化）。"""
    path, box = item
    des = rootsift(read_gray(path, box))
    if des is None:
        return np.zeros(len(_VOCAB), np.float32)
    # 每个描述子找最近视觉词（|a|²-2ab+|b|²，|a| 常数可省）
    d2 = (des ** 2).sum(1)[:, None] - 2 * des @ _VOCAB.T + (_VOCAB ** 2).sum(1)[None, :]
    words = d2.argmin(1)
    return np.bincount(words, minlength=len(_VOCAB)).astype(np.float32)


def sample_descriptors(paths, n_target, rng):
    """从均匀抽样的图里收集描述子，用于建词典。"""
    out, taken = [], 0
    step = max(1, len(paths) // max(1, n_target // NFEAT))
    for p in paths[::step]:
        d = rootsift(read_gray(p))
        if d is not None:
            out.append(d)
            taken += len(d)
        if taken >= n_target:
            break
    D = np.concatenate(out, axis=0)
    if len(D) > n_target:
        D = D[rng.choice(len(D), n_target, replace=False)]
    return D


def read_boxes(txt):
    if not txt.exists():
        return []
    boxes = []
    for line in txt.read_text().strip().splitlines():
        parts = line.split()
        if len(parts) == 4:
            boxes.append(tuple(int(float(v)) for v in parts))
    return boxes


def sort_key(p):
    return int(p.stem) if p.stem.isdigit() else p.stem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="../../data_full")
    ap.add_argument("--out", default="./features_bow")
    ap.add_argument("--vocab-size", type=int, default=512)
    ap.add_argument("--sample-descriptors", type=int, default=400_000)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    data, out = Path(args.data), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    t0 = time.time()

    gal = sorted((p for p in (data / "gallery").iterdir()
                  if p.suffix.lower() in IMG_EXT), key=sort_key)
    if args.limit:
        gal = gal[: args.limit]

    qdir, tdir = data / "query", data / "query_txt"
    qs = sorted((p for p in qdir.iterdir() if p.suffix.lower() in IMG_EXT),
                key=sort_key)
    items, owners, names = [], [], []
    for qi, p in enumerate(qs):
        for b in (read_boxes(tdir / (p.stem + ".txt")) or [None]):
            items.append((p, b))
            owners.append(qi)
        names.append(p.name)

    # ---------- ① 建词典 ----------
    print(f"[vocab] 采样描述子（目标 {args.sample_descriptors}）…", flush=True)
    D = sample_descriptors(gal, args.sample_descriptors, rng)
    print(f"[vocab] 拿到 {D.shape}，k-means K={args.vocab_size} …", flush=True)
    km = MiniBatchKMeans(n_clusters=args.vocab_size, batch_size=8192,
                         n_init=3, max_iter=100, random_state=args.seed)
    km.fit(D)
    V = km.cluster_centers_.astype(np.float32)
    np.save(out / "vocab.npy", V)
    print(f"[vocab] 完成，用时 {time.time()-t0:.0f}s", flush=True)

    # ---------- ② 编码 ----------
    tasks = [(str(p), None) for p in gal] + [(str(p), b) for p, b in items]
    print(f"[encode] {len(tasks)} 张（gallery {len(gal)} + query {len(items)}）", flush=True)
    feats = []
    with Pool(args.workers, initializer=_init_worker, initargs=(V,)) as pool:
        for k, h in enumerate(pool.imap(encode, tasks, chunksize=32), 1):
            feats.append(h)
            if k % 2000 == 0 or k == len(tasks):
                print(f"  {k}/{len(tasks)}  ({time.time()-t0:.0f}s)", flush=True)
    H = np.stack(feats)

    # ---------- ③ tf-idf + 归一化 ----------
    ng = len(gal)
    df = (H[:ng] > 0).sum(0).astype(np.float32)
    idf = np.log((ng + 1) / (df + 1)).astype(np.float32)
    np.save(out / "idf.npy", idf)
    W = H * idf[None, :]
    W = np.sqrt(W)                                    # Hellinger
    W /= (np.linalg.norm(W, axis=1, keepdims=True) + 1e-8)

    np.save(out / "gallery_feats.npy", W[:ng].astype(np.float32))
    json.dump([p.name for p in gal], open(out / "gallery_names.json", "w"))
    np.save(out / "query_feats.npy", W[ng:].astype(np.float32))
    json.dump(owners, open(out / "query_owner.json", "w"))
    json.dump([b for _, b in items], open(out / "query_boxes.json", "w"))
    json.dump(names, open(out / "query_names.json", "w"))
    json.dump({"backbone": "bow", "dim": int(W.shape[1]),
               "n_gallery": ng, "n_query": len(names), "n_boxes": len(items),
               "vocab_size": args.vocab_size},
              open(out / "meta.json", "w"), indent=2)

    nnz = (W[:ng] > 0).sum(1)
    print(f"[done] {out.resolve()}")
    print(f"  gallery {W[:ng].shape}  query {W[ng:].shape}")
    print(f"  每图非零视觉词：中位 {int(np.median(nnz))} / {args.vocab_size}")
    print(f"  总用时 {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
