"""生成「query 1–5 的 top-10 + 实例定位框」图（作业要求项）。

排序直接用指定 rankList，不改动任何名次。
定位框优先取该特征目录下 verify_report.json 的结果（标准参数）；没有的话
用放宽参数（比值 0.85、contrastThreshold 0.01）现场重试，仅用于画图。

用法：
    python fig_q1_5.py --features ./features_full \
        --ranklist ./features_full/rankList_verified.txt --out q1_5_top10.png
    python fig_q1_5.py --features ./features_bow \
        --ranklist ./features_bow/rankList_bow.txt --out b_q1_5_top10.png
"""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(4)

CELL = 240
TOP = 30
FONT_PATH = "/System/Library/Fonts/Supplemental/Arial.ttf"


def font(sz):
    try:
        return ImageFont.truetype(FONT_PATH, sz)
    except Exception:
        return ImageFont.load_default()


def gray(path, box=None, ms=480, shrink=0.0):
    im = Image.open(path).convert("RGB")
    if box:
        x, y, w, h = box
        dx, dy = int(w * shrink), int(h * shrink)
        x, y, w, h = x + dx, y + dy, w - 2 * dx, h - 2 * dy
        W, H = im.size
        im = im.crop((max(0, x), max(0, y), min(W, x + w), min(H, y + h)))
    s = min(1.0, ms / max(im.size))
    if s < 1.0:
        im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
    return np.asarray(im.convert("L"))


def relaxed_loc(sift, bf, qpath, qbox, gpath):
    gq = gray(qpath, qbox)
    gg = gray(gpath)
    k1, d1 = sift.detectAndCompute(gq, None)
    k2, d2 = sift.detectAndCompute(gg, None)
    if d1 is None or d2 is None:
        return None, 0
    mm = bf.knnMatch(d1, d2, k=2)
    good = [m for p in mm if len(p) == 2
            for m, nn in [p] if m.distance < 0.85 * nn.distance]
    if len(good) < 4:
        return None, 0
    src = np.float32([k1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([k2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0, maxIters=2000)
    if H is None or mask is None:
        return None, 0
    mask = mask.ravel().astype(bool)
    n = int(mask.sum())
    if n < 3:
        return None, n
    gs = min(1.0, 480 / max(Image.open(gpath).size))
    pts = dst.reshape(-1, 2)[mask] / gs
    x0, y0 = pts.min(0)
    x1, y1 = pts.max(0)
    px, py = 0.2 * (x1 - x0), 0.2 * (y1 - y0)
    return [x0 - px, y0 - py, x1 + px, y1 + py], n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", default="./features_full")
    ap.add_argument("--data", default="../../data_full")
    ap.add_argument("--ranklist", default=None)
    ap.add_argument("--out", default="q1_5_top10.png")
    ap.add_argument("--nq", type=int, default=5)
    args = ap.parse_args()

    D = Path(args.data)
    F = Path(args.features)
    rank = Path(args.ranklist) if args.ranklist else F / "rankList_verified.txt"
    outdir = Path(__file__).parent.parent / "report" / "figs"
    outdir.mkdir(parents=True, exist_ok=True)

    rep_path = F / "verify_report.json"
    rep = json.load(open(rep_path)) if rep_path.exists() else {}

    qnames = json.load(open(F / "query_names.json"))
    boxes = json.load(open(F / "query_boxes.json"))
    owner = json.load(open(F / "query_owner.json"))
    order = [l.split(":", 1)[1].split()
             for l in rank.read_text().strip().splitlines()]

    sift = cv2.SIFT_create(nfeatures=3000, contrastThreshold=0.01)
    bf = cv2.BFMatcher(cv2.NORM_L2)

    nq = args.nq
    W, H = CELL * 11, TOP + CELL * nq
    canvas = Image.new("RGB", (W, H), "white")
    dr = ImageDraw.Draw(canvas)

    def tile(img, x, y, bg=(250, 250, 250)):
        """把图等比缩进 CELL×CELL 的白底方块里居中，返回 (缩放比, 偏移x, 偏移y)。"""
        box = Image.new("RGB", (CELL, CELL), bg)
        im = img.copy()
        s = min(CELL / im.width, CELL / im.height)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))),
                       Image.LANCZOS)
        ox, oy = (CELL - im.width) // 2, (CELL - im.height) // 2
        box.paste(im, (ox, oy))
        canvas.paste(box, (x, y))
        return s, x + ox, y + oy

    stats = []
    for qi in range(nq):
        y = TOP + qi * CELL
        if qi > 0:                                   # 行分隔线
            dr.line([(0, y), (W, y)], fill=(215, 215, 215), width=1)

        q = Image.open(D / "query" / qnames[qi]).convert("RGB")
        s, ox, oy = tile(q, 0, y, bg=(236, 236, 236))
        qb = [boxes[i] for i, o in enumerate(owner) if o == qi]
        for b in qb:
            if b is None:
                continue
            x, yy, w, h = b
            dr.rectangle([ox + x * s, oy + yy * s,
                          ox + (x + w) * s, oy + (yy + h) * s],
                         outline=(230, 30, 30), width=3)
        dr.text((3, y + 2), f"Q{qi+1}", fill=(190, 0, 0), font=font(20))

        cand = rep.get(f"Q{qi+1}", {}).get("candidates", {})
        got = 0
        for k, name in enumerate(order[qi][:10]):
            key = name if name.endswith(".jpg") else name + ".jpg"
            p = D / "gallery" / key
            gi = Image.open(p).convert("RGB")
            s, ox, oy = tile(gi, CELL * (k + 1), y)

            loc, inl = None, 0
            d = cand.get(key)
            if d and d.get("loc"):
                loc, inl = d["loc"], d["inliers"]
            else:
                for b in qb:
                    lb, nn = relaxed_loc(sift, bf, D / "query" / qnames[qi], b, p)
                    if lb and nn > inl:
                        loc, inl = lb, nn
            if loc:
                got += 1
                x0, y0, x1, y1 = loc
                dr.rectangle([ox + x0 * s, oy + y0 * s,
                              ox + x1 * s, oy + y1 * s],
                             outline=(0, 210, 60), width=3)
            dr.text((CELL * (k + 1) + 4, y + 3), str(k + 1),
                    fill=(255, 190, 0), font=font(18))
        stats.append(got)
        print(f"  Q{qi+1}: {got}/10 有定位框")

    canvas.save(outdir / args.out)
    print(f"[out] {outdir/args.out}  合计 {sum(stats)}/{10*nq}")


if __name__ == "__main__":
    main()
