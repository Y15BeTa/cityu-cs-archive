"""打包提交用的 zip：程序 + 报告 + 两个 rankList。

用法：
    python package.py --name "余同学_CS5187_A1"
"""

import argparse
import shutil
import zipfile
from pathlib import Path

SCRIPTS = [
    "run_extract.py", "run_bow.py", "run_verify.py",
    "run_handcrafted.py", "run_retrieval.py",
    "evaluate.py", "audit.py", "fig_q1_5.py",
]
RANKS = [
    ("features_full/rankList_verified.txt", "rankList_A.txt"),
    ("features_bow/rankList_verified.txt", "rankList_B.txt"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="CS5187_A1")
    args = ap.parse_args()

    code = Path(__file__).parent
    root = code.parent.parent          # …/Assignment1
    out = root / f"{args.name}.zip"
    report = root / "report" / "report.pdf"

    missing = [s for s in SCRIPTS if not (code / s).exists()]
    missing += [src for src, _ in RANKS if not (code / src).exists()]
    if not report.exists():
        missing.append(str(report))
    if missing:
        raise SystemExit("缺少文件：\n  " + "\n  ".join(missing))

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for s in SCRIPTS:
            z.write(code / s, f"code/{s}")
        for src, dst in RANKS:
            z.write(code / src, f"rankList/{dst}")
        z.write(report, f"report/{report.name}")

    print(f"[zip] {out}  ({out.stat().st_size/1024/1024:.1f} MB)")
    with zipfile.ZipFile(out) as z:
        for i in z.infolist():
            print(f"  {i.file_size/1024:>9.1f} KB  {i.filename}")


if __name__ == "__main__":
    main()
