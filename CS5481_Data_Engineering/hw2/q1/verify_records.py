#!/usr/bin/env python3
"""Q1 自检工具 —— 检查 LLM 生成的记录是否满足题目硬约束。

用法：
    cd ~/Documents/CS5481/hw2/q1
    source ../../.venv/bin/activate
    python verify_records.py q1a_records.csv

它会逐条打印 ✅/❌，你把整段输出贴进 Q1_记录.md 的「验证结论」里。
"""

import sys

import pandas as pd

REQUIRED_COLS = ["user_id", "movie_id", "rating", "timestamp"]
EXPECTED = 20


def main(path: str) -> int:
    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        print(f"❌ 找不到文件：{path}")
        return 1

    print("=" * 62)
    print(f"文件：{path}")
    print(f"形状：{df.shape[0]} 行 × {df.shape[1]} 列")
    print("=" * 62)
    print(df.head(25).to_string(index=False))
    print("=" * 62)

    fails = 0

    def check(label, cond, detail=""):
        nonlocal fails
        if cond:
            print(f"✅ {label}" + (f"  →  {detail}" if detail else ""))
        else:
            print(f"❌ {label}" + (f"  →  {detail}" if detail else ""))
            fails += 1

    # 1. 列名
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    check("列齐全（user_id, movie_id, rating, timestamp）", not missing,
          "缺：" + ", ".join(missing) if missing else "4 列都在")

    if missing:
        return 1

    # 2. 记录数
    check(f"记录数恰好 {EXPECTED}", len(df) == EXPECTED, f"实际 {len(df)} 行")

    # 3. rating 是 1~5 的整数
    rating_num = pd.to_numeric(df["rating"], errors="coerce")
    is_int = bool(rating_num.notna().all() and (rating_num == rating_num.round()).all())
    in_range = bool(rating_num.between(1, 5).all())
    check("rating 为整数", is_int, f"取值 {sorted(df['rating'].unique().tolist())}")
    check("rating 在 [1, 5] 内", in_range,
          f"范围 {rating_num.min()} ~ {rating_num.max()}")

    # 4. 至少 5 个用户 / 5 部电影
    n_users = df["user_id"].nunique()
    n_movies = df["movie_id"].nunique()
    check("不同用户数 ≥ 5", n_users >= 5, f"{n_users} 个")
    check("不同电影数 ≥ 5", n_movies >= 5, f"{n_movies} 部")

    # 5. (user_id, movie_id) 唯一
    dup = df.duplicated(subset=["user_id", "movie_id"]).sum()
    check("(user_id, movie_id) 组合唯一", dup == 0, f"重复 {dup} 条")

    # 6. 无缺失
    na = int(df[REQUIRED_COLS].isna().sum().sum())
    check("无缺失值", na == 0, f"缺失 {na} 个单元格")

    print("=" * 62)
    if fails == 0:
        print("🎉 全部通过 —— 可以把这段输出贴进 Q1_记录.md 了")
    else:
        print(f"⚠️  {fails} 项未通过，回去改 prompt 让 LLM 重出")
    print("=" * 62)
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    sys.exit(main(sys.argv[1]))
