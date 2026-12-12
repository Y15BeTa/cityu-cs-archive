#!/usr/bin/env python3
"""CS5351 PaperTrace 提交包验收。

用法:
    python3 check_zip.py <解压后的项目根> [--strict]

读取同目录的 zip_manifest.json，检查课程 p9 目录树与 D1-D9 的必备路径，
再做报告篇幅、README 四项内容、transcript 命名和敏感信息粗筛。
退出码: 0 = 无结构性失败; 1 = 有 FAIL(--strict 下 WARN 也算失败)。
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "zip_manifest.json"

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__",
             ".pytest_cache", ".ruff_cache", ".mypy_cache", ".local"}
TEXT_EXT = {".md", ".txt", ".yaml", ".yml", ".json", ".jsonc", ".py",
            ".toml", ".ini", ".cfg", ".cff", ".sh", ".html", ".example"}
MAX_SCAN_BYTES = 2 * 1024 * 1024

SECRETS = [
    ("openai-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("anthropic key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("github token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
    ("aws key id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("key assignment", re.compile(r"(OPENAI|ANTHROPIC|DEEPSEEK|GOOGLE)_API_KEY\s*=\s*['\"]?[A-Za-z0-9_-]{8,}")),
]
ABS_PATHS = [
    ("macOS home path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("windows home path", re.compile(r"[A-Za-z]:\\\\Users\\\\")),
]

RANK = {"PASS": 0, "WARN": 1, "FAIL": 2}


def words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\u2019-]*", text))


def cjk(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def check_readme(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    low = text.lower()
    missing = []
    if "github.com" not in low:
        missing.append("GitHub URL")
    for pattern, label in ((r"\boffline\b", "offline test"),
                           (r"\blive\b", "live test"),
                           (r"\bfull\b", "full suite")):
        if not re.search(pattern, low):
            missing.append(label)
    gate_terms = ("test approval", "static analysis", "schema", "semantic",
                  "regression", "ai-use")
    if sum(1 for t in gate_terms if t in low) < 3:
        missing.append("blocking-gate design")
    if missing:
        return "FAIL", "missing: " + ", ".join(missing)
    return "PASS", "purpose, layout, test commands, repo URL present"


def check_report(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    w, c = words(text), cjk(text)
    detail = f"{w} words, {c} CJK chars"
    if c > 100:
        return "FAIL", detail + " (report must be English)"
    if w > 10000:
        return "FAIL", detail + " (over 10,000 words)"
    if w < 4000:
        return "FAIL", detail + " (placeholder, not a >15-page report)"
    if w < 7500:
        return "WARN", detail + " (may fall short of 15 pages at 12 pt)"
    return "PASS", detail


def check_entry(root: Path, e: dict) -> list[tuple[str, str]]:
    path = root / e["path"]
    required = e.get("required", True)
    out: list[tuple[str, str]] = []
    kind = e.get("kind", "file")

    if kind == "dir":
        if not path.is_dir():
            out.append(("FAIL" if required else "WARN", "missing directory"))
            return out
        pattern = e.get("pattern")
        if pattern:
            exclude = set(e.get("exclude", []))
            files = sorted(p for p in path.glob(pattern) if p.is_file() and p.name not in exclude)
        else:
            files = sorted(p for p in path.rglob("*")
                           if p.is_file() and not any(part in SKIP_DIRS for part in p.parts))
        need = int(e.get("min_files", 1))
        if len(files) < need:
            out.append(("FAIL" if required else "WARN", f"{len(files)} file(s), need >= {need}"))
        else:
            out.append(("PASS", f"{len(files)} file(s)"))
        if e["path"] == "test/live" and [p.name for p in files] == ["README.md"]:
            out.append(("WARN", "README only; no live test collected"))
        if "transcript_names" in e.get("checks", []) and files:
            bad = [p.name for p in files if not re.search(r"\d{7,9}", p.stem)]
            if bad:
                out.append(("WARN", "name lacks student ID: " + ", ".join(bad[:5])))
        return out

    if not path.is_file():
        return [("FAIL" if required else "WARN", "missing file")]
    if path.stat().st_size == 0:
        return [("FAIL", "empty file")]
    out.append(("PASS", ""))

    for check in e.get("checks", []):
        if check == "readme_course_items":
            out.append(check_readme(path))
        elif check == "report_budget":
            out.append(check_report(path))
        elif check == "transcript_names":
            pass
        else:
            out.append(("WARN", f"unknown check {check!r}"))
    return out


def scan(root: Path) -> tuple[list[str], list[str]]:
    secrets, abs_paths = [], []
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in TEXT_EXT:
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        try:
            if p.stat().st_size > MAX_SCAN_BYTES:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for label, rx in SECRETS:
                if rx.search(line):
                    secrets.append(f"{p.relative_to(root)}:{i}: {label}")
            for label, rx in ABS_PATHS:
                if rx.search(line):
                    abs_paths.append(f"{p.relative_to(root)}:{i}: {label}")
    return secrets[:20], abs_paths[:20]


def scan_cjk(root: Path, allow: list[str]) -> tuple[list[tuple[int, str]], int]:
    hits: list[tuple[int, str]] = []
    total = 0
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in TEXT_EXT:
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        rel = str(p.relative_to(root))
        if any(fnmatch.fnmatch(rel, pat) for pat in allow):
            continue
        try:
            if p.stat().st_size > MAX_SCAN_BYTES:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        n = cjk(text)
        if n:
            hits.append((n, rel))
            total += n
    hits.sort(reverse=True)
    return hits, total


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="解压后的项目根目录")
    ap.add_argument("--strict", action="store_true", help="WARN 也计为失败")
    ap.add_argument("--allow-cjk", action="append", default=[], metavar="GLOB",
                    help="允许保留中文的文件 glob，可重复，如 'transcripts/*raw*.jsonl'")
    args = ap.parse_args()

    root = Path(args.root).expanduser().resolve()
    if not root.is_dir():
        print(f"not a directory: {root}")
        return 2

    entries = json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"]
    counts = {"PASS": 0, "WARN": 0, "FAIL": 0}
    print(f"CS5351 PaperTrace ZIP 验收\nroot: {root}\n" + "-" * 72)

    for e in entries:
        results = check_entry(root, e)
        worst = max((RANK[s] for s, _ in results), default=0)
        status = {0: "PASS", 1: "WARN", 2: "FAIL"}[worst]
        counts[status] += 1
        detail = "; ".join(d for s, d in results if d) or "-"
        print(f"[{status}] {e['path']:<42} {e['group']:<10} {detail}")

    secrets, abs_paths = scan(root)
    if secrets:
        counts["WARN"] += 1
        print("\n[WARN] 疑似密钥（提交前人工确认）")
        for s in secrets:
            print("  " + s)
    if abs_paths:
        counts["WARN"] += 1
        print("\n[WARN] 绝对本机路径（提交前清理）")
        for s in abs_paths[:10]:
            print("  " + s)

    cjk_hits, cjk_total = scan_cjk(root, args.allow_cjk)
    if cjk_hits:
        counts["WARN"] += 1
        print(f"\n[WARN] 中文内容：{len(cjk_hits)} 个文件、{cjk_total} 个汉字（提交前须全部英文化）")
        for n, rel in cjk_hits[:12]:
            print(f"  {n:6d}  {rel}")
        if len(cjk_hits) > 12:
            print(f"  ... 另 {len(cjk_hits) - 12} 个文件")

    print("-" * 72)
    print(f"PASS {counts['PASS']}  WARN {counts['WARN']}  FAIL {counts['FAIL']}")
    if counts["FAIL"]:
        return 1
    if args.strict and counts["WARN"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
