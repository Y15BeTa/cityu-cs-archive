"""CS5187 Assignment 1 — 方法 B：传统手工特征（分块 HSV 颜色直方图 + LBP 纹理）

思路
----
不做任何学习，纯手工设计两个「描述子」，拼成一个长向量：
  1) HSV 分块颜色直方图 —— 回答「这块区域是什么颜色、颜色怎么分布」
     - 转 HSV（对光照比 RGB 稳）
     - 把图切成 3×3，每块单独统计 8×4×4 的 3D 直方图（= 空间布局也保留了）
  2) LBP 纹理直方图 —— 回答「表面是光滑/粗糙/有边缘」
     - 8 邻域 uniform LBP，切 2×2 网格
最后两块各自做 Hellinger（开根号）归一化 → 拼接 → 整体 L2 归一化。

输出目录结构**和 run_extract.py 一致**，所以 run_retrieval.py 可以直接吃。

用法：
    python run_handcrafted.py --data ../../data_full --out ./features_hsv_lbp
    python run_handcrafted.py --data ../../data_full --out ./features_hsv_lbp --limit 200
"""

import argparse
import json
from pathlib import Path
from multiprocessing import Pool

import numpy as np
import cv2
from PIL import Image

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

GRID_C, BINS = 3, (8, 4, 4)      # 颜色：3×3 块，每块 8×4×4
GRID_T = 2                        # 纹理：2×2 块
SIDE = 128                        # 统一缩放到 128×128 再算（快且可比）


# ---------- LBP 的 59 个 uniform pattern 查找表 ----------
def _build_lbp_lut():
    lut = np.zeros(256, np.uint8)
    nxt = 0
    for code in range(256):
        bits = [(code >> i) & 1 for i in range(8)]
        transitions = sum(bits[i] != bits[(i + 1) % 8] for i in range(8))
        if transitions <= 2:                 # uniform
            lut[code] = nxt
            nxt += 1
        else:
            lut[code] = 58                   # 非 uniform 全归一类
    return lut


HOG_CELLS, HOG_BINS = 8, 9
HOG_DIM = (HOG_CELLS - 1) ** 2 * 4 * HOG_BINS      # 7×7 个块 × 2×2 cell × 9 bin = 1764


def hog_feat(gray: np.ndarray) -> np.ndarray:
    """手写 HOG：Sobel 梯度 → 8×8 cell 的 9 方向幅值直方图 → 2×2 块 L2 归一化。"""
    g64 = cv2.resize(gray, (64, 64), interpolation=cv2.INTER_AREA).astype(np.float32)
    gx = cv2.Sobel(g64, cv2.CV_32F, 1, 0, ksize=1)
    gy = cv2.Sobel(g64, cv2.CV_32F, 0, 1, ksize=1)
    mag = np.hypot(gx, gy)
    ang = (np.degrees(np.arctan2(gy, gx)) % 180.0) / (180.0 / HOG_BINS)
    b = np.clip(ang.astype(np.int32), 0, HOG_BINS - 1)

    cs = 64 // HOG_CELLS
    hist = np.zeros((HOG_CELLS, HOG_CELLS, HOG_BINS), np.float32)
    for i in range(HOG_CELLS):
        for j in range(HOG_CELLS):
            m = mag[i * cs:(i + 1) * cs, j * cs:(j + 1) * cs].ravel()
            bb = b[i * cs:(i + 1) * cs, j * cs:(j + 1) * cs].ravel()
            hist[i, j] = np.bincount(bb, weights=m, minlength=HOG_BINS)

    out = []
    for i in range(HOG_CELLS - 1):
        for j in range(HOG_CELLS - 1):
            blk = hist[i:i + 2, j:j + 2].ravel()
            out.append(blk / (np.linalg.norm(blk) + 1e-6))
    return np.concatenate(out).astype(np.float32)

LBP_LUT = _build_lbp_lut()

PARTS = ["hsv", "lbp", "hog"]        # 默认三路全开


def _init_worker(parts):
    global PARTS
    PARTS = parts
LBP_BINS = 59
_OFF = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]


def color_feat(rgb: np.ndarray) -> np.ndarray:
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    H, W = hsv.shape[:2]
    out = []
    for i in range(GRID_C):
        for j in range(GRID_C):
            cell = hsv[i * H // GRID_C:(i + 1) * H // GRID_C,
                       j * W // GRID_C:(j + 1) * W // GRID_C]
            h = cv2.calcHist([cell], [0, 1, 2], None, list(BINS),
                             [0, 180, 0, 256, 0, 256]).ravel()
            h = h / (h.sum() + 1e-8)
            out.append(np.sqrt(h))                    # Hellinger
    f = np.concatenate(out).astype(np.float32)
    return f


def lbp_feat(gray: np.ndarray) -> np.ndarray:
    g = gray.astype(np.int16)
    h, w = g.shape
    p = np.pad(g, 1, mode="edge")
    code = np.zeros((h, w), np.uint8)
    for k, (dy, dx) in enumerate(_OFF):
        nb = p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
        code |= ((nb >= g).astype(np.uint8) << k)
    idx = LBP_LUT[code]
    out = []
    for i in range(GRID_T):
        for j in range(GRID_T):
            cell = idx[i * h // GRID_T:(i + 1) * h // GRID_T,
                       j * w // GRID_T:(j + 1) * w // GRID_T]
            hist = np.bincount(cell.ravel(), minlength=LBP_BINS).astype(np.float32)
            hist /= (hist.sum() + 1e-8)
            out.append(np.sqrt(hist))
    return np.concatenate(out)


def crop_box(img: Image.Image, box):
    if box is None:
        return img
    x, y, w, h = box
    W, H = img.size
    x0, y0 = max(0, min(int(x), W - 1)), max(0, min(int(y), H - 1))
    x1, y1 = min(W, x0 + max(1, int(w))), min(H, y0 + max(1, int(h)))
    return img.crop((x0, y0, x1, y1))


def one(item):
    path, box = item
    with Image.open(path) as im:
        im = crop_box(im.convert("RGB"), box).resize((SIDE, SIDE), Image.BILINEAR)
    rgb = np.asarray(im, dtype=np.uint8)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

    parts = []
    if "hsv" in PARTS:
        parts.append(color_feat(rgb))
    if "lbp" in PARTS:
        parts.append(lbp_feat(gray))
    if "hog" in PARTS:
        parts.append(hog_feat(gray))

    # 每一路各自 L2 归一化，保证三路权重相当
    parts = [(p / (np.linalg.norm(p) + 1e-8)).astype(np.float32) for p in parts]
    f = np.concatenate(parts)
    return (f / (np.linalg.norm(f) + 1e-8)).astype(np.float32)


def read_boxes(txt_path: Path):
    if not txt_path.exists():
        return []
    boxes = []
    for line in txt_path.read_text().strip().splitlines():
        parts = line.split()
        if len(parts) == 4:
            boxes.append(tuple(int(float(v)) for v in parts))
    return boxes


def sort_key(p):
    return int(p.stem) if p.stem.isdigit() else p.stem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="../../data_full")
    ap.add_argument("--out", default="./features_hsv_lbp")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--parts", default="hsv,lbp,hog",
                    help="逗号分隔：hsv / lbp / hog")
    args = ap.parse_args()

    global PARTS
    PARTS = [x.strip() for x in args.parts.split(",") if x.strip()]

    data, out = Path(args.data), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    # ---------- 建任务清单 ----------
    gal = sorted((p for p in (data / "gallery").iterdir()
                  if p.suffix.lower() in IMG_EXT), key=sort_key)
    if args.limit:
        gal = gal[: args.limit]

    qdir, tdir = data / "query", data / "query_txt"
    qs = sorted((p for p in qdir.iterdir() if p.suffix.lower() in IMG_EXT),
                key=sort_key)
    items, owners, names = [], [], []
    for qi, p in enumerate(qs):
        boxes = read_boxes(tdir / (p.stem + ".txt")) or [None]
        for b in boxes:
            items.append((p, b))
            owners.append(qi)
        names.append(p.name)

    tasks = [(str(p), None) for p in gal] + [(str(p), b) for p, b in items]
    print(f"[plan] gallery {len(gal)} + query bbox {len(items)} = {len(tasks)} 张", flush=True)
    dim_c = GRID_C * GRID_C * int(np.prod(BINS))
    dim_t = GRID_T * GRID_T * LBP_BINS
    dim_h = HOG_DIM
    total = (dim_c if "hsv" in PARTS else 0) + (dim_t if "lbp" in PARTS else 0) \
        + (dim_h if "hog" in PARTS else 0)
    print(f"[dim ] 颜色 {dim_c} + 纹理 {dim_t} + HOG {dim_h} | 实际启用 "
          f"{'+'.join(PARTS)} = {total}", flush=True)

    with Pool(args.workers, initializer=_init_worker, initargs=(PARTS,)) as pool:
        feats = []
        for k, f in enumerate(pool.imap(one, tasks, chunksize=64), 1):
            feats.append(f)
            if k % 2000 == 0 or k == len(tasks):
                print(f"  {k}/{len(tasks)}", flush=True)
    F = np.stack(feats)

    # ---------- 拆分保存 ----------
    ng = len(gal)
    np.save(out / "gallery_feats.npy", F[:ng])
    json.dump([p.name for p in gal], open(out / "gallery_names.json", "w"))
    np.save(out / "query_feats.npy", F[ng:])
    json.dump(owners, open(out / "query_owner.json", "w"))
    json.dump([b for _, b in items], open(out / "query_boxes.json", "w"))
    json.dump(names, open(out / "query_names.json", "w"))
    json.dump({"backbone": "hsv_lbp", "dim": int(F.shape[1]),
               "n_gallery": ng, "n_query": len(names), "n_boxes": len(items)},
              open(out / "meta.json", "w"), indent=2)
    print(f"[done] {out.resolve()}  gallery={F[:ng].shape} query={F[ng:].shape}")


if __name__ == "__main__":
    main()
