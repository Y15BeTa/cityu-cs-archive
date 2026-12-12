"""CS5187 Assignment 1 — 生成 rankList + 可视化 top-10

用法：
    python run_retrieval.py                          # 生成 rankList.txt
    python run_retrieval.py --with-ext               # 名字带 .jpg
    python run_retrieval.py --visual 5               # 另存 query 1-5 的 top-10 拼图

输入（run_extract.py 的产物）：
    features/gallery_feats.npy  (N,D)  已 L2 归一化
    features/gallery_names.json
    features/query_feats.npy    (B,D)  —— 每个 (query, bbox) 一行
    features/query_owner.json   [0, 0, 1, 2, ...]
    features/query_names.json

输出：
    rankList_<backbone>.txt     Q1..Q50 每行 N 个名字，按相似度降序
    vis_query{1..k}.png         （可选）top-10 拼图，直接用进报告
"""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--features", default="./features")
    ap.add_argument("--data", default="./data")
    ap.add_argument("--out", default=None, help="默认 rankList_<backbone>.txt")
    ap.add_argument("--with-ext", action="store_true",
                    help="输出带扩展名（默认只输出数字名，格式见作业样例）")
    ap.add_argument("--topk", type=int, default=10, help="报告里展示前 k 个")
    ap.add_argument("--visual", type=int, default=0, metavar="K",
                    help="为前 K 个 query 生成 top-10 拼图")
    args = ap.parse_args()

    feat = Path(args.features)
    data = Path(args.data)

    G = np.load(feat / "gallery_feats.npy")          # (N, D) 已归一化
    gnames = json.load(open(feat / "gallery_names.json"))
    Q = np.load(feat / "query_feats.npy")            # (B, D) 每个 bbox 一行
    qnames = json.load(open(feat / "query_names.json"))
    owner = json.load(open(feat / "query_owner.json"))  # 第 i 行属于第几个 query
    boxes_per_box = (json.load(open(feat / "query_boxes.json"))
                     if (feat / "query_boxes.json").exists()
                     else [None] * len(owner))
    meta = json.load(open(feat / "meta.json")) if (feat / "meta.json").exists() else {}
    backbone = meta.get("backbone", "model")

    print(f"[in] gallery={G.shape}  query_boxes={Q.shape}  "
          f"queries={len(qnames)}  backbone={backbone}")

    # 余弦相似度：两边都已 L2 归一化 → 一次矩阵乘法算完所有 query bbox
    sims_box = Q @ G.T                                # (B, N)
    print(f"[sim] per-box {sims_box.shape}  "
          f"min={sims_box.min():.3f} max={sims_box.max():.3f}")

    # 一个 query 可能有 2 个 bbox → 对每个 gallery 取「更像的那个框」的相似度
    sims = np.full((len(qnames), sims_box.shape[1]), -1.0, dtype=np.float32)
    for i, qi in enumerate(owner):
        np.maximum(sims[qi], sims_box[i], out=sims[qi])
    print(f"[sim] merged  {sims.shape}")

    # 降序索引
    order = np.argsort(-sims, axis=1)

    # ---- 写 rankList ----
    out = Path(args.out) if args.out else feat / f"rankList_{backbone}.txt"
    def fmt(name: str) -> str:
        return name if args.with_ext else Path(name).stem
    with open(out, "w") as f:
        for qi in range(len(qnames)):
            names = [fmt(gnames[j]) for j in order[qi]]
            f.write(f"Q{qi + 1}: " + " ".join(names) + "\n")
    print(f"[out] {out}  ({len(qnames)} 行 × {len(gnames)} 个名字)")

    # ---- 控制台预览 ----
    print(f"\n--- 预览（每个 query 的 top-{args.topk}）---")
    for qi in range(min(len(qnames), 3)):
        top = [(gnames[j], sims[qi, j]) for j in order[qi][:args.topk]]
        print(f"\nQ{qi + 1} ({qnames[qi]}):")
        print("  " + "  ".join(f"{n}({s:.3f})" for n, s in top))

    # ---- 可视化 ----
    if args.visual:
        vis = min(args.visual, len(qnames))
        cell, cols = 160, 11
        for qi in range(vis):
            rows = args.topk
            canvas = Image.new("RGB", (cell * cols, cell), "white")
            draw = ImageDraw.Draw(canvas)
            qpath = data / "query" / qnames[qi]
            try:
                qimg = Image.open(qpath).convert("RGB")
                qimg.thumbnail((cell, cell))         # 保持长宽比，不拉伸
                canvas.paste(qimg, (0, 0))
                # 把原图坐标系里的 bbox 缩放到缩略图上
                W, H = Image.open(qpath).size
                sx, sy = qimg.width / W, qimg.height / H
                for i, bqi in enumerate(owner):
                    if bqi != qi:
                        continue
                    box = boxes_per_box[i]
                    if box is None:
                        continue
                    x, y, w, h = box
                    draw.rectangle([x * sx, y * sy,
                                    (x + w) * sx, (y + h) * sy],
                                   outline="red", width=2)
                draw.text((4, 4), "QUERY", fill="red")
            except Exception:
                pass
            for k, j in enumerate(order[qi][:rows]):
                p = data / "gallery" / gnames[j]
                if not p.exists():
                    continue
                im = Image.open(p).convert("RGB").resize((cell, cell))
                canvas.paste(im, (cell * (k + 1), 0))
                draw.text((cell * (k + 1) + 4, 4), f"{k + 1}", fill="yellow")
            save = feat / f"vis_query{qi + 1}.png"
            canvas.save(save)
            print(f"[vis] {save}")


if __name__ == "__main__":
    main()
