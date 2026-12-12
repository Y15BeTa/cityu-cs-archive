#!/usr/bin/env python3
"""Q3 —— 建库、灌测试数据、跑 5 条 SQL，并对照手工计算的期望值。

用法：cd ~/Documents/CS5481/hw2 && ../.venv/bin/python q3/run_q3.py
"""

import re
import sqlite3
import sys
from pathlib import Path

SQL_FILE = Path(__file__).with_name("q3_queries.sql")

# ---- 手工推导的期望结果（数据是自己造的，可以精确算）----
EXPECTED = {
    "(a)": [(1, "Alice", 2), (2, "Bob", 2), (3, "Carol", 2),
            (4, "David", 1), (5, "Eve", 1), (6, "Frank", 1),
            (7, "Grace", 1), (8, "Heidi", 1)],
    "(b)": [(1, "Data Cleaning Sprint", 3000),
            (2, "Streaming Pipeline", 1600),
            (3, "Query Optimisation", 3600),
            (4, "Index Design", 600),
            (5, "LLM Data Prep", 0)],
    # C1 → 当天只有 p4 的 50 分；C2 → 70 分并列，取 attempt 7（p6）；
    # C3 → 当天最高是 p8 的 75（attempt 13）。p8 的全期最佳 95 在 09-01，必须被日期条件排除
    "(c)": [(5, 4, "David", 50), (7, 6, "Frank", 70), (13, 8, "Heidi", 75)],
    "(d)": [(2, "Bob", 175, 2, 87.5), (1, "Alice", 150, 2, 75.0),
            (3, "Carol", 110, 2, 55.0), (8, "Heidi", 95, 1, 95.0),
            (7, "Grace", 88, 1, 88.0), (6, "Frank", 70, 1, 70.0),
            (5, "Eve", 60, 1, 60.0), (4, "David", 50, 1, 50.0)],
    "(e)": [(i, n, f"{n.lower()}@uni.edu.hk") for i, n in
            zip(range(9, 21), ["Ivan", "Judy", "Ken", "Lily", "Mona", "Nina",
                               "Oscar", "Peggy", "Quinn", "Rita", "Sam", "Tina"])],
}


def split_sql(text: str):
    """把文件切成 (DDL/DML 段, {小问: SQL})。"""
    parts = text.split("-- === ")
    setup = parts[0]
    queries = {}
    for chunk in parts[1:]:
        tag = chunk.split("\n")[0].strip()          # "(a)"
        body = chunk.split("\n", 1)[1]
        # 去掉段尾的注释行
        lines = [ln for ln in body.splitlines() if not ln.startswith("-- ===")]
        queries[tag] = "\n".join(lines).strip()
    return setup, queries


def show(rows, cols):
    widths = [max(len(str(c)), *(len(str(r[i])) for r in rows)) if rows else len(str(c))
              for i, c in enumerate(cols)]
    print("  " + " | ".join(str(c).ljust(w) for c, w in zip(cols, widths)))
    print("  " + "-+-".join("-" * w for w in widths))
    for r in rows:
        print("  " + " | ".join(str(v).ljust(w) for v, w in zip(r, widths)))


def main() -> int:
    text = SQL_FILE.read_text(encoding="utf-8")
    setup, queries = split_sql(text)

    conn = sqlite3.connect(":memory:")
    conn.executescript(setup)

    print(f"SQLite {sqlite3.sqlite_version} · 方言：SQLite")
    print(f"数据：Participants {conn.execute('SELECT COUNT(*) FROM Participants').fetchone()[0]} 行 / "
          f"Challenges {conn.execute('SELECT COUNT(*) FROM Challenges').fetchone()[0]} 行 / "
          f"Attempts {conn.execute('SELECT COUNT(*) FROM Attempts').fetchone()[0]} 行")

    ok = True
    for tag in ["(a)", "(b)", "(c)", "(d)", "(e)"]:
        sql = queries[tag]
        body = "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))
        assert not re.search(r"\bover\s*\(", body.lower()), f"{tag} uses a window function"
        cur = conn.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = [tuple(r) for r in cur.fetchall()]
        print(f"\n=== {tag} ===")
        show(rows, cols)

        exp = EXPECTED[tag]
        same = len(rows) == len(exp) and all(
            tuple(r) == tuple(e) for r, e in zip(rows, exp))
        print(f"  期望一致：{'✅' if same else '❌'}")
        if not same:
            ok = False
            print(f"  期望：{exp}")

    # (c) 禁用窗口函数的硬性检查
    c_sql = queries["(c)"].lower()
    assert "row_number" not in c_sql and "rank(" not in c_sql and "dense_rank" not in c_sql

    print("\n" + ("🎉 五条 SQL 全部与手工期望一致" if ok else "⚠️ 有差异，见上"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
