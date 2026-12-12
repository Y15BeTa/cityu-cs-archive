#!/usr/bin/env python3
"""Verify the Chinese-to-English translation batch.

Compares each file against cjk_before.json: no CJK left, and heading /
fence / link counts unchanged. Exit 1 if any file has problems.
Usage: python3 verify_translation.py [--only path ...]
"""
from __future__ import annotations
import argparse
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1] / "PaperTrace"
BACKUP = HERE.parents[1] / "个人工作记录" / "中文底稿备份_20261125"
SNAP = HERE / "cjk_before.json"
CJK = re.compile(r"[\u4e00-\u9fff]")
FENCE_MARK = chr(96) * 3


def stats(text: str) -> dict:
    return {
        "cjk": len(CJK.findall(text)),
        "headings": sum(1 for line in text.splitlines() if line.startswith("#")),
        "fences": text.count(FENCE_MARK),
        "links": len(re.findall(r"\]\([^)]+\)", text)),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", default=None)
    args = parser.parse_args()
    rows = json.loads(SNAP.read_text())
    only = set(args.only) if args.only else None
    bad = 0
    checked = 0
    for row in rows:
        rel = row["path"]
        if only and rel not in only:
            continue
        checked += 1
        path = ROOT / rel
        if not path.exists():
            print(f"[MISSING] {rel}")
            bad += 1
            continue
        now = stats(path.read_text(errors="ignore"))
        base = BACKUP / rel
        before = stats(base.read_text(errors="ignore")) if base.exists() else {k: row[k] for k in ("headings", "fences", "links")}
        problems = []
        if now["cjk"]:
            problems.append(f"{now['cjk']} CJK left")
        for key in ("headings", "fences", "links"):
            if now[key] != before[key]:
                problems.append(f"{key} {before[key]} -> {now[key]}")
        if problems:
            bad += 1
            print(f"[FAIL] {rel}: " + "; ".join(problems))
    print(f"checked {checked} file(s), {bad} with problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
