"""Build audit sheets for the 25 test queries (pooled top-10: global vs regions).

Each sheet: left = query crop (the instance) + full query with box;
right = numbered candidates (union, max 20).  Index numbers are what the
annotator uses; the label file is out/audit_labels.json.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import OUT, ROOT, load_feats

DATA = ROOT / "data" / "full"
AUD = OUT / "audit"
AUD.mkdir(exist_ok=True)
CELL = 200
COLS = 5


def load_split():
    rows = list(csv.DictReader(open(OUT / "split_dev_test.csv")))
    return {int(r["q"]) - 1: r["split"] for r in rows}


def main():
    G, Q, gnames, qnames, owner, boxes = load_feats()
    nq = len(qnames)
    per_q = {q: [] for q in range(nq)}
    for b, q in zip(boxes, owner):
        per_q[q].append(b)
    Sg = Q @ G.T
    Sg_full = np.full((nq, len(gnames)), -1.0, np.float32)
    for b, q in enumerate(owner):
        np.maximum(Sg_full[q], Sg[b], out=Sg_full[q])
    Sr = np.load(OUT / "scores_regions.npy")

    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["test", "dev"])
    args = ap.parse_args()
    split = load_split()
    test_qs = [q for q, s in split.items() if s == args.split]
    all_pool = {}
    for q in test_qs:
        og = list(np.argsort(-Sg_full[q])[:10])
        orr = list(np.argsort(-Sr[q])[:10])
        pool = []
        for j in og + orr:
            if int(j) not in [p[0] for p in pool]:
                pool.append((int(j), ("G" if int(j) in og else "") + ("R" if int(j) in orr else "")))
        all_pool[q] = pool

        b = max(per_q[q], key=lambda z: z[2] * z[3])
        with Image.open(DATA / "query" / qnames[q]) as im:
            full = im.convert("RGB")
        W, H = full.size
        x, y, w, h = [int(v) for v in b]
        crop = full.crop((x, y, x + w, y + h)).resize((360, 360))
        thumb = full.copy()
        thumb.thumbnail((360, 260))
        d = ImageDraw.Draw(thumb)
        sc = thumb.width / W
        d.rectangle([x * sc, y * sc, (x + w) * sc, (y + h) * sc], outline=(255, 0, 0), width=3)

        rows = (len(pool) + COLS - 1) // COLS
        sheet = Image.new("RGB", (360 + 20 + COLS * (CELL + 8), max(380, rows * (CELL + 26)) + 30), (255, 255, 255))
        sheet.paste(crop, (0, 0))
        sheet.paste(thumb, (0, 372)) if False else None
        dr = ImageDraw.Draw(sheet)
        dr.text((4, 366), f"Q{q+1}  {qnames[q]}  r_q={((w*h)/(W*H)):.3f}", fill=(0, 0, 0))
        for i, (j, tag) in enumerate(pool):
            r, c = divmod(i, COLS)
            with Image.open(DATA / "gallery" / gnames[j]) as gim:
                t = gim.convert("RGB")
                t.thumbnail((CELL, CELL))
            px = 380 + c * (CELL + 8)
            py = 30 + r * (CELL + 26)
            sheet.paste(t, (px, py))
            dr.text((px, py + t.height + 2), f"#{i+1} {tag}", fill=(0, 0, 0))
        sheet.save(AUD / f"Q{q+1:02d}.jpg", quality=92)
        print("sheet", q + 1, "pool", len(pool))
    pool_name = "pool.json" if args.split == "test" else f"pool_{args.split}.json"
    json.dump({f"Q{q+1}": [p[0] for p in all_pool[q]] for q in test_qs},
              open(AUD / pool_name, "w"), indent=1)


if __name__ == "__main__":
    main()
