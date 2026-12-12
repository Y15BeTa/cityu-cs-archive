"""Build sheets that show, per audited query, only the false positives.

Each tile is labelled with the method(s) that ranked it in their top-10 and
the rank, so the taxonomy can separate 'cost of regions' from 'cost of global'.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from common import OUT, ROOT, load_feats

DATA = ROOT / "data" / "full"
FP = OUT / "fp"
FP.mkdir(exist_ok=True)
CELL = 200
COLS = 5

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

pool = json.load(open(OUT / "audit" / "pool.json"))
labels = json.load(open(OUT / "audit_labels.json"))

manifest = {}
for k, v in labels.items():
    if v.get("exclude"):
        continue
    q = int(k[1:]) - 1
    ids = pool[k]
    pos = set(v["pos"])
    og = [int(j) for j in np.argsort(-Sg_full[q])[:10]]
    orr = [int(j) for j in np.argsort(-Sr[q])[:10]]
    fps = []
    for idx, gid in enumerate(ids, 1):
        if idx in pos:
            continue
        tags = []
        if gid in og:
            tags.append(f"G{og.index(gid)+1}")
        if gid in orr:
            tags.append(f"R{orr.index(gid)+1}")
        fps.append((idx, gid, "+".join(tags)))
    b = max(per_q[q], key=lambda z: z[2] * z[3])
    with Image.open(DATA / "query" / qnames[q]) as im:
        full = im.convert("RGB")
    W, H = full.size
    x, y, w, h = [int(t) for t in b]
    crop = full.crop((x, y, x + w, y + h)).resize((300, 300))
    rows = max(1, (len(fps) + COLS - 1) // COLS)
    sheet = Image.new("RGB", (320 + COLS * (CELL + 8), max(320, rows * (CELL + 24)) + 20), (255, 255, 255))
    sheet.paste(crop, (0, 0))
    dr = ImageDraw.Draw(sheet)
    dr.text((2, 304), f"Q{q+1} {qnames[q]}  FPs={len(fps)}", fill=(0, 0, 0))
    for i, (idx, gid, tags) in enumerate(fps):
        r, c = divmod(i, COLS)
        with Image.open(DATA / "gallery" / gnames[gid]) as gim:
            t = gim.convert("RGB")
            t.thumbnail((CELL, CELL))
        px = 330 + c * (CELL + 8)
        py = 20 + r * (CELL + 24)
        sheet.paste(t, (px, py))
        dr.text((px, py + t.height + 2), f"#{idx} {tags}", fill=(0, 0, 0))
    sheet.save(FP / f"Q{q+1:02d}.jpg", quality=92)
    manifest[f"Q{q+1}"] = [{"idx": idx, "gid": gid, "tags": tags} for idx, gid, tags in fps]
    print(f"Q{q+1}: {len(fps)} FPs")

json.dump(manifest, open(FP / "manifest.json", "w"), indent=1)
print("total FPs:", sum(len(v) for v in manifest.values()))
