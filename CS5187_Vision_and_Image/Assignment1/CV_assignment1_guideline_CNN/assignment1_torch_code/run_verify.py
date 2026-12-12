"""CS5187 Assignment 1 — 方法 A 第二阶段：SIFT + RANSAC 空间校验与重排

它解决两件事
------------
1) **定位**：在 gallery 图里框出实例的位置（单应矩阵把 query 的四个角投过去）
2) **重排**：全局特征排名靠后、但其实真的是同一个实例的图，会被「关键点内点数」救回来

流程
----
  第 1 阶段（run_extract.py 已完成）：bbox 裁剪 → resnet18 → 余弦相似度 → 取 top-K
  第 2 阶段（本脚本）：
      query 裁剪图 ──SIFT──┐
                           ├── knn 匹配 + 比值检验 → findHomography(RANSAC) → 内点数
      gallery 候选图 ─SIFT─┘
      新分数 = 余弦 + beta * min(内点数/30, 1)
      → 重排 → 输出 rankList + 定位框可视化

用法
----
    python run_verify.py --features ./features_full --data ../../data_full --topk 60
    python run_verify.py --features ./features_full --data ../../data_full --limit-queries 2 --topk 20
"""

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

cv2.setNumThreads(1)          # 我们自己在 query 上并行，关掉内部线程避免打架

MAX_SIDE = 480                # 匹配前统一缩到这个尺寸（够用且快）


def load_image(path, box=None, max_side=MAX_SIDE, shrink=0.0):
    """返回 (灰度图, 原图尺寸, 缩放比)。box 用原图坐标。
    shrink>0 时把框往里收一圈，去掉边框上附带的背景（实测能压掉背景误配）。"""
    with Image.open(path) as im:
        im = im.convert("RGB")
        if box is not None:
            x, y, w, h = box
            if shrink > 0:
                dx, dy = int(w * shrink), int(h * shrink)
                x, y, w, h = x + dx, y + dy, w - 2 * dx, h - 2 * dy
            W, H = im.size
            x0, y0 = max(0, min(int(x), W - 1)), max(0, min(int(y), H - 1))
            x1 = min(W, x0 + max(1, int(w)))
            y1 = min(H, y0 + max(1, int(h)))
            im = im.crop((x0, y0, x1, y1))
        scale = min(1.0, max_side / max(im.size))
        if scale < 1.0:
            im = im.resize((int(im.width * scale), int(im.height * scale)),
                           Image.BILINEAR)
        return np.asarray(im.convert("L")), scale


def make_sift():
    return cv2.SIFT_create(nfeatures=1500, contrastThreshold=0.02)


def verify(sift, gray_q, gray_g, bf):
    """返回 (内点数, 单应矩阵或 None, 好匹配数)。"""
    kp1, des1 = sift.detectAndCompute(gray_q, None)
    kp2, des2 = sift.detectAndCompute(gray_g, None)
    if des1 is None or des2 is None or len(kp1) < 8 or len(kp2) < 8:
        return 0, None, 0, None

    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for pair in matches if len(pair) == 2
            for m, n in [pair] if m.distance < 0.75 * n.distance]
    if len(good) < 8:
        return 0, None, len(good), None

    src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0, maxIters=2000)
    if H is None or mask is None:
        return 0, None, len(good), None
    mask = mask.ravel().astype(bool)
    return int(mask.sum()), H, len(good), dst.reshape(-1, 2)[mask]


def located_box(H, q_size_scaled, g_scale, inlier_pts=None):
    """优先用「内点坐标的外接矩形」（紧贴实际匹配到的特征），
    没有内点时退化成「把 query 四角经 H 投影」。"""
    if inlier_pts is not None and len(inlier_pts) >= 4:
        pts = inlier_pts / g_scale
        x0, y0 = pts.min(0)
        x1, y1 = pts.max(0)
        pad_x, pad_y = 0.2 * (x1 - x0), 0.2 * (y1 - y0)   # 外扩 20%，更像「实例框」
        return [float(x0 - pad_x), float(y0 - pad_y),
                float(x1 + pad_x), float(y1 + pad_y)]
    qw, qh = q_size_scaled
    corners = np.float32([[0, 0], [qw, 0], [qw, qh], [0, qh]]).reshape(-1, 1, 2)
    proj = cv2.perspectiveTransform(corners, H).reshape(-1, 2) / g_scale
    x0, y0 = proj.min(0)
    x1, y1 = proj.max(0)
    return [float(x0), float(y0), float(x1), float(y1)]


def box_is_sane(b, w, h):
    x0, y0, x1, y1 = b
    if x1 <= x0 or y1 <= y0:
        return False
    area = (x1 - x0) * (y1 - y0)
    if area > 1.5 * w * h:                 # 框比图还大 → 投歪了
        return False
    return -0.2 * w < x0 and -0.2 * h < y0 and x1 < 1.2 * w and y1 < 1.2 * h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", default="./features_full")
    ap.add_argument("--data", default="../../data_full")
    ap.add_argument("--topk", type=int, default=60, help="对前 K 个候选做校验")
    ap.add_argument("--beta", type=float, default=0.20, help="内点加分权重")
    ap.add_argument("--min-inliers", type=int, default=8,
                    help="算「校验通过」的最低内点数（实测负样本中位 4、正样本中位 13）")
    ap.add_argument("--sat", type=float, default=20.0, help="内点加分饱和点")
    ap.add_argument("--crop-shrink", type=float, default=0.0,
                    help="查询框内缩比例（默认 0）。实测 0.10 能抑制背景误配但 P@10 下降，故默认不内缩")
    ap.add_argument("--save-top", type=int, default=100, help="保存前多少名进 rankList")
    ap.add_argument("--limit-queries", type=int, default=0)
    ap.add_argument("--visual", type=int, default=10, help="给前 K 个 query 画定位图")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    feat, data = Path(args.features), Path(args.data)

    G = np.load(feat / "gallery_feats.npy")
    gnames = json.load(open(feat / "gallery_names.json"))
    Q = np.load(feat / "query_feats.npy")
    qnames = json.load(open(feat / "query_names.json"))
    owner = json.load(open(feat / "query_owner.json"))
    boxes = json.load(open(feat / "query_boxes.json"))

    nq = len(qnames)
    n_use = min(args.limit_queries or nq, nq)

    sims_box = Q @ G.T
    sims = np.full((nq, len(gnames)), -1.0, np.float32)
    for i, qi in enumerate(owner):
        np.maximum(sims[qi], sims_box[i], out=sims[qi])

    bf = cv2.BFMatcher(cv2.NORM_L2)
    sift = make_sift()
    report = {}
    new_scores = sims.copy()
    t0 = time.time()

    for qi in range(n_use):
        row = sims[qi]
        cand = np.argsort(-row)[: args.topk]
        q_rows = [i for i, o in enumerate(owner) if o == qi]
        q_gray = [load_image(data / "query" / qnames[qi], boxes[i],
                             shrink=args.crop_shrink)[0]
                  for i in q_rows]

        best = {}
        for j in cand:
            gj, gscale = load_image(data / "gallery" / gnames[int(j)])
            inl_best, H_best, good_best, ipts_best = 0, None, 0, None
            for gq in q_gray:
                inl, H, good, ipts = verify(sift, gq, gj, bf)
                if inl > inl_best:
                    inl_best, H_best, good_best, ipts_best = inl, H, good, ipts
            if inl_best > 0:
                bonus = args.beta * min(inl_best / args.sat, 1.0)
                new_scores[qi, j] = float(row[j]) + bonus
                Himg = Image.open(data / "gallery" / gnames[int(j)]).size
                lb = (located_box(H_best, (q_gray[0].shape[1], q_gray[0].shape[0]),
                                  gscale, ipts_best)
                      if H_best is not None else None)
                if lb and not box_is_sane(lb, Himg[0], Himg[1]):
                    lb = None
                best[int(j)] = {"inliers": int(inl_best), "good": int(good_best),
                                "cos": float(row[j]), "loc": lb}
            else:
                best[int(j)] = {"inliers": 0, "good": int(good_best),
                                "cos": float(row[j]), "loc": None}

        verified = sum(1 for v in best.values() if v["inliers"] >= args.min_inliers)
        moved = int((np.argsort(-new_scores[qi])[: args.topk] != cand).sum())
        report[f"Q{qi+1}"] = {"query": qnames[qi],
                              "verified": verified,
                              "rescored_moves": moved,
                              "candidates": {gnames[k]: v for k, v in best.items()}}
        print(f"  Q{qi+1:<2} 校验 {len(cand)} 个候选 | 通过(≥{args.min_inliers}内点) {verified:>2} | "
              f"前{args.topk}名变动 {moved:>2} | {time.time()-t0:5.1f}s", flush=True)

    # ---------- 输出 ----------
    order = np.argsort(-new_scores, axis=1)
    out = Path(args.out) if args.out else feat / "rankList_verified.txt"
    with open(out, "w") as f:
        for qi in range(nq):
            f.write(f"Q{qi+1}: " + " ".join(Path(gnames[j]).stem for j in order[qi]) + "\n")
    print(f"[out] {out}  ({nq} 行 × {len(gnames)} 个名字)")

    json.dump(report, open(feat / "verify_report.json", "w"), ensure_ascii=False)
    print(f"[out] {feat/'verify_report.json'}")

    # ---------- 定位可视化 ----------
    if args.visual:
        ldir = feat / "located"
        ldir.mkdir(exist_ok=True)
        CELL, COLS = 320, 4
        for qi in range(min(args.visual, nq)):
            v = report[f"Q{qi+1}"]["candidates"]
            items = [(k, d) for k, d in v.items() if d["loc"]]
            items.sort(key=lambda kv: -kv[1]["inliers"])
            if not items:
                continue
            show = items[:COLS]
            canvas = Image.new("RGB", (CELL * (len(show) + 1), CELL), "white")
            dr = ImageDraw.Draw(canvas)
            qi_img = Image.open(data / "query" / qnames[qi]).convert("RGB")
            qi_img.thumbnail((CELL, CELL), Image.LANCZOS)
            canvas.paste(qi_img, (0, 0))
            dr.text((4, 4), f"Q{qi+1} query", fill="red")
            for c, (name, d) in enumerate(show, 1):
                im = Image.open(data / "gallery" / name).convert("RGB")
                s = min(CELL / im.width, CELL / im.height)   # 等比缩进 CELL×CELL
                im = im.resize((max(1, int(im.width * s)),
                                max(1, int(im.height * s))), Image.LANCZOS)
                canvas.paste(im, (CELL * c, 0))
                x0, y0, x1, y1 = d["loc"]
                dr.rectangle([CELL * c + x0 * s, y0 * s,
                              CELL * c + x1 * s, y1 * s], outline="lime", width=3)
                dr.text((CELL * c + 4, 4), f"inl={d['inliers']}", fill="yellow")
            canvas.save(ldir / f"loc_Q{qi+1}.png")
        print(f"[vis] {ldir}")


if __name__ == "__main__":
    main()
