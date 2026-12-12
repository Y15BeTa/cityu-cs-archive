"""CS5187 Assignment 1 — 特征提取（batch + MPS 加速版，支持多个 bbox）

用法：
    python run_extract.py --data ../../data_full --out ./features_full
    python run_extract.py --data ../../data_full --limit 200      # 冒烟测试

产出（--out 目录）：
    gallery_feats.npy     (N, D) float32，已 L2 归一化
    gallery_names.json    ["0.jpg", "1.jpg", ...]   与行一一对应
    query_feats.npy       (B, D)  —— 每个 (query, bbox) 一行！
    query_owner.json      [0, 0, 1, 2, 2, ...]  第 i 行属于第几个 query
    query_names.json      ["0.jpg", ...]        50 个
    meta.json             { backbone, dim, n_gallery, n_query, n_boxes }
"""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def build_backbone(name: str) -> nn.Module:
    if name == "resnet18":
        m = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
        m.fc = nn.Identity()                       # 512
    elif name == "resnet50":
        m = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V2)
        m.fc = nn.Identity()                       # 2048
    elif name == "vgg16":
        # 修掉 starter code 的 bug：原来喂的是整个 vgg11（1000 类 logits）
        m = nn.Sequential(
            models.vgg16(weights=models.VGG16_Weights.IMAGENET1K_V1).features,
            nn.AdaptiveAvgPool2d((1, 1)),
            nn.Flatten(),                          # 512
        )
    else:
        raise ValueError(f"未知 backbone: {name}")
    return m.eval()


def pick_device() -> torch.device:
    if torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def read_boxes(txt_path: Path):
    """query_txt 每行是 'x y w h'；可能有 1 行（1 个实例）或 2 行。"""
    if not txt_path.exists():
        return []
    boxes = []
    for line in txt_path.read_text().strip().splitlines():
        parts = line.split()
        if len(parts) == 4:
            x, y, w, h = (int(float(v)) for v in parts)
            boxes.append((x, y, w, h))
    return boxes


def crop(img: Image.Image, box):
    if box is None:
        return img
    x, y, w, h = box
    W, H = img.size
    x0, y0 = max(0, min(x, W - 1)), max(0, min(y, H - 1))
    x1, y1 = min(W, x0 + max(1, w)), min(H, y0 + max(1, h))
    return img.crop((x0, y0, x1, y1))


class ImageFolder(Dataset):
    def __init__(self, items, tf):
        self.items = items          # [(path, box_or_None), ...]
        self.tf = tf

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        path, box = self.items[i]
        with Image.open(path) as im:
            im = crop(im.convert("RGB"), box)
        return self.tf(im), i


@torch.no_grad()
def extract(model, loader, device, dim):
    out = torch.zeros(len(loader.dataset), dim, dtype=torch.float32)
    for x, idx in loader:
        out[idx] = model(x.to(device, non_blocking=True)).float().cpu()
    return torch.nn.functional.normalize(out, dim=1, p=2).numpy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="./data")
    ap.add_argument("--out", default="./features")
    ap.add_argument("--backbone", default="resnet18",
                    choices=["resnet18", "resnet50", "vgg16"])
    ap.add_argument("--batch-size", type=int, default=48)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    data, out = Path(args.data), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    device = pick_device()
    model = build_backbone(args.backbone).to(device)
    print(f"[env] device={device}  backbone={args.backbone}", flush=True)

    tf = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])
    dim = 512 if args.backbone in ("resnet18", "vgg16") else 2048

    # ---------- gallery ----------
    gal = sorted((p for p in (data / "gallery").iterdir()
                  if p.suffix.lower() in IMG_EXT),
                 key=lambda p: int(p.stem) if p.stem.isdigit() else p.stem)
    if args.limit:
        gal = gal[: args.limit]
    print(f"[gallery] {len(gal)} 张", flush=True)

    dl = DataLoader(ImageFolder([(p, None) for p in gal], tf),
                    batch_size=args.batch_size, shuffle=False,
                    num_workers=args.workers)
    gf = extract(model, dl, device, dim)
    np.save(out / "gallery_feats.npy", gf)
    json.dump([p.name for p in gal], open(out / "gallery_names.json", "w"))
    print(f"[gallery] 特征 {gf.shape}", flush=True)

    # ---------- query（每个 bbox 一行）----------
    qdir, tdir = data / "query", data / "query_txt"
    qs = sorted((p for p in qdir.iterdir() if p.suffix.lower() in IMG_EXT),
                key=lambda p: int(p.stem) if p.stem.isdigit() else p.stem)

    items, owners, names = [], [], []
    for qi, p in enumerate(qs):
        boxes = read_boxes(tdir / (p.stem + ".txt"))
        if not boxes:
            boxes = [None]                     # 没 bbox 就用整图
        for b in boxes:
            items.append((p, b))
            owners.append(qi)
        names.append(p.name)
    print(f"[query] {len(names)} 张图 → {len(items)} 个 bbox", flush=True)

    qf = extract(model, DataLoader(ImageFolder(items, tf),
                                   batch_size=args.batch_size, shuffle=False,
                                   num_workers=args.workers), device, dim)
    np.save(out / "query_feats.npy", qf)
    json.dump(owners, open(out / "query_owner.json", "w"))
    json.dump([b for _, b in items], open(out / "query_boxes.json", "w"))
    json.dump(names, open(out / "query_names.json", "w"))
    print(f"[query] 特征 {qf.shape}", flush=True)

    json.dump({"backbone": args.backbone, "dim": dim,
               "n_gallery": len(gal), "n_query": len(names),
               "n_boxes": len(items)},
              open(out / "meta.json", "w"), indent=2)
    print(f"[done] {out.resolve()}", flush=True)


if __name__ == "__main__":
    main()
