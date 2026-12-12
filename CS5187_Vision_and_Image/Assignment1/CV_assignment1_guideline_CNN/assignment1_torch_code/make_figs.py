"""生成报告用的配图（高分辨率），输出到 ../report/figs/。

用法：python make_figs.py
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CODE = Path(__file__).parent
DATA = Path("../../data_full")
FULL = CODE / "features_full"
HSVB = CODE / "features_hsv_lbp"
OUT = CODE.parent / "report" / "figs"
OUT.mkdir(parents=True, exist_ok=True)

CELL = 420
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"


def font(sz):
    try:
        return ImageFont.truetype(FONT, sz)
    except Exception:
        return ImageFont.load_default()


def fit(img, cell):
    s = min(cell / img.width, cell / img.height)
    return img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))))


def load_meta(feat: Path):
    gnames = json.load(open(feat / "gallery_names.json"))
    qnames = json.load(open(feat / "query_names.json"))
    owner = json.load(open(feat / "query_owner.json"))
    boxes = json.load(open(feat / "query_boxes.json"))
    return gnames, qnames, owner, boxes


def order_of(feat: Path, ranklist=None):
    G = np.load(feat / "gallery_feats.npy")
    Q = np.load(feat / "query_feats.npy")
    gnames, qnames, owner, boxes = load_meta(feat)
    nq = len(qnames)
    sb = Q @ G.T
    S = np.full((nq, len(G)), -1.0, np.float32)
    for i, qi in enumerate(owner):
        np.maximum(S[qi], sb[i], out=S[qi])
    if ranklist:
        n2i = {n: i for i, n in enumerate(gnames)}
        rl = []
        for line in Path(ranklist).read_text().strip().splitlines()[:nq]:
            rl.append([n2i[p + ".jpg"] if p + ".jpg" in n2i else n2i[p]
                       for p in line.split(":", 1)[1].split()])
        if len(rl) == nq:
            return np.array([r[:len(G)] for r in rl]), gnames, qnames, owner, boxes
    return np.argsort(-S, axis=1), gnames, qnames, owner, boxes


def draw_query_row(canvas, dr, y, qi, qnames, owner, boxes):
    q = Image.open(DATA / "query" / qnames[qi]).convert("RGB")
    ow, oh = q.size
    q = fit(q, CELL)
    canvas.paste(q, (0, y))
    sx, sy = q.width / ow, q.height / oh
    for i, o in enumerate(owner):
        if o != qi or boxes[i] is None:
            continue
        x, b, w, h = boxes[i]
        dr.rectangle([x * sx, y + b * sy, (x + w) * sx, y + (b + h) * sy],
                     outline=(255, 40, 40), width=4)


def strip(orders, qi, gnames, qnames, owner, boxes, n=10, title="", inl=None,
          locate=None):
    cols = n + 1
    canvas = Image.new("RGB", (CELL * cols, CELL + 34), "white")
    dr = ImageDraw.Draw(canvas)
    draw_query_row(canvas, dr, 34, qi, qnames, owner, boxes)
    dr.text((6, 6), title, fill=(200, 0, 0), font=font(22))
    for k, j in enumerate(orders[qi][:n]):
        p = DATA / "gallery" / gnames[j]
        if not p.exists():
            continue
        im = fit(Image.open(p).convert("RGB"), CELL)
        canvas.paste(im, (CELL * (k + 1), 34))
        dr.text((CELL * (k + 1) + 6, 39), str(k + 1), fill=(255, 220, 0), font=font(20))
        if inl and gnames[j] in inl:
            d = inl[gnames[j]]
            if locate and d.get("loc"):
                x0, y0, x1, y1 = d["loc"]
                s = im.width / Image.open(p).width
                dr.rectangle([CELL * (k + 1) + x0 * s, 34 + y0 * s,
                              CELL * (k + 1) + x1 * s, 34 + y1 * s],
                             outline=(0, 255, 70), width=4)
            dr.text((CELL * (k + 1) + 6, CELL + 8),
                    f"inl={d['inliers']}", fill=(120, 120, 120), font=font(17))
    return canvas


def main():
    rep = json.load(open(FULL / "verify_report.json"))

    ver_order, gnames, qnames, owner, boxes = order_of(
        FULL, FULL / "rankList_verified.txt")
    base_order, *_ = order_of(FULL)
    b_order, b_gn, b_qn, b_ow, b_bx = order_of(HSVB)

    def inl(qi):
        return rep.get(f"Q{qi+1}", {}).get("candidates", {})

    # 图 1：Q20 定位（校验后前 4）
    for qi in (19, 26):
        s = strip(ver_order, qi, gnames, qnames, owner, boxes, n=4,
                  title=f"Q{qi+1}  verified + localized", inl=inl(qi), locate=True)
        s.save(OUT / f"loc_Q{qi+1}.png")
        print(OUT / f"loc_Q{qi+1}.png")

    # 图 2：Q27 基线 vs 校验后（各 top-6，上下两行）
    a = strip(base_order, 26, gnames, qnames, owner, boxes, n=6,
              title="Q27  (a) baseline: global CNN cosine only", inl=inl(26))
    b = strip(ver_order, 26, gnames, qnames, owner, boxes, n=6,
              title="Q27  (b) + SIFT/RANSAC re-ranking", inl=inl(26), locate=True)
    both = Image.new("RGB", (a.width, a.height * 2), "white")
    both.paste(a, (0, 0)); both.paste(b, (0, a.height))
    both.save(OUT / "cmp_Q27.png")
    print(OUT / "cmp_Q27.png")

    # 图 3：方法 B 在同一 query 上的 top-6
    c = strip(b_order, 26, b_gn, b_qn, b_ow, b_bx, n=6,
              title="Q27  Method B (HSV + LBP handcrafted)")
    c.save(OUT / "methodB_Q27.png")
    print(OUT / "methodB_Q27.png")


if __name__ == "__main__":
    main()
