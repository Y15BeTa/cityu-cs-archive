"""生成「基线 vs 校验后」的并排审计图，用来人工判断方法 A 的两阶段到底有没有帮忙。

用法：
    # 只看几个 query，两行对比（上=基线 top-10，下=校验后 top-10）
    python audit.py --features ./features_full --data ../../data_full \
        --compare ./features_full/rankList_verified.txt --queries 18,20,27

    # 全部 50 个 query，用校验后的顺序，每张表 5 个
    python audit.py --features ./features_full --data ../../data_full \
        --ranklist ./features_full/rankList_verified.txt
"""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CELL, K = 128, 10


def load_order(feat: Path):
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
    return G, gnames, qnames, boxes, owner, S, np.argsort(-S, axis=1)


def name2idx(gnames):
    return {n: i for i, n in enumerate(gnames)}


def parse_ranklist(path: Path, n2i: dict, nq: int):
    orders = []
    for line in Path(path).read_text().strip().splitlines():
        assert line.startswith("Q"), line[:20]
        parts = line.split(":", 1)[1].split()
        orders.append([n2i[p + ".jpg"] if p + ".jpg" in n2i else n2i[p] for p in parts])
        if len(orders) == nq:
            break
    return orders


def draw_row(canvas, dr, y, data: Path, qpath: Path, box_list, order, gnames, inl=None):
    q = Image.open(qpath).convert("RGB")
    W, H = q.size
    q.thumbnail((CELL, CELL))
    canvas.paste(q, (0, y))
    sx, sy = q.width / W, q.height / H
    for b in box_list:
        if b is None:
            continue
        x, yy, w, h = b
        dr.rectangle([x * sx, y + yy * sy, (x + w) * sx, y + (yy + h) * sy],
                     outline="red", width=2)
    for k, j in enumerate(order[:K]):
        p = data / "gallery" / gnames[j]
        if not p.exists():
            continue
        canvas.paste(Image.open(p).convert("RGB").resize((CELL, CELL)),
                     (CELL * (k + 1), y))
        dr.text((CELL * (k + 1) + 2, y + 2), str(k + 1), fill="yellow")
        tag = Path(gnames[j]).stem
        if inl and gnames[j] in inl:
            tag += f" i{inl[gnames[j]]['inliers']}"
        dr.text((CELL * (k + 1) + 2, y + CELL - 12), tag, fill="yellow")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", default="./features_full")
    ap.add_argument("--data", default="../../data_full")
    ap.add_argument("--ranklist", default=None, help="用这份顺序出审计表")
    ap.add_argument("--compare", default=None, help="和基线并排对比（只对这些 query）")
    ap.add_argument("--queries", default="", help="逗号分隔的 1-based query 编号")
    ap.add_argument("--per-sheet", type=int, default=5)
    ap.add_argument("--outdir", default=None)
    args = ap.parse_args()

    feat, data = Path(args.features), Path(args.data)
    outdir = Path(args.outdir) if args.outdir else feat.parent / "audit"
    outdir.mkdir(parents=True, exist_ok=True)

    G, gnames, qnames, boxes, owner, S, base_order = load_order(feat)
    n2i = name2idx(gnames)
    nq = len(qnames)

    rep_path = feat / "verify_report.json"
    rep = json.load(open(rep_path)) if rep_path.exists() else {}

    # 每行的 bbox 列表
    per_q_boxes = {qi: [] for qi in range(nq)}
    for i, qi in enumerate(owner):
        per_q_boxes[qi].append(boxes[i])

    def inl_of(qi):
        return rep.get(f"Q{qi+1}", {}).get("candidates", {})

    sel = ([int(s) - 1 for s in args.queries.split(",")] if args.queries
           else list(range(nq)))

    if args.compare:
        new_order = parse_ranklist(Path(args.compare), n2i, nq)
        for qi in sel:
            canvas = Image.new("RGB", (CELL * (K + 1), CELL * 2), "white")
            dr = ImageDraw.Draw(canvas)
            qp = data / "query" / qnames[qi]
            draw_row(canvas, dr, 0, data, qp, per_q_boxes[qi],
                     list(base_order[qi]), gnames, inl_of(qi))
            draw_row(canvas, dr, CELL, data, qp, per_q_boxes[qi],
                     new_order[qi], gnames, inl_of(qi))
            dr.text((2, 2), f"Q{qi+1} BASELINE", fill="red")
            dr.text((2, CELL + 2), f"Q{qi+1} VERIFIED", fill="lime")
            canvas.save(outdir / f"cmp_Q{qi+1:02d}.png")
            print(f"cmp_Q{qi+1:02d}.png")
        return

    order = parse_ranklist(Path(args.ranklist), n2i, nq) if args.ranklist else base_order
    for sheet_start in range(0, len(sel), args.per_sheet):
        qs = sel[sheet_start:sheet_start + args.per_sheet]
        canvas = Image.new("RGB", (CELL * (K + 1), CELL * len(qs)), "white")
        dr = ImageDraw.Draw(canvas)
        for r, qi in enumerate(qs):
            draw_row(canvas, dr, r * CELL, data, data / "query" / qnames[qi],
                     per_q_boxes[qi], order[qi], gnames, inl_of(qi))
            dr.text((2, r * CELL + 2), f"Q{qi+1}", fill="red")
        name = f"sheet_{sheet_start // args.per_sheet + 1:02d}_Q{qs[0]+1}-{qs[-1]+1}.png"
        canvas.save(outdir / name)
        print(name)


if __name__ == "__main__":
    main()
