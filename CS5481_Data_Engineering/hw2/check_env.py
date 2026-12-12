#!/usr/bin/env python3
"""CS5481 Assignment 2 — 环境自检脚本

用途：一次性确认「数据 + 依赖包」全部就绪。
跑法：cd ~/Documents/CS5481/hw2 && python check_env.py
"""

import os
import sqlite3
import sys
import warnings

warnings.filterwarnings("ignore")

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
OK, FAIL = "✅", "❌"
errors = []


def check(label, fn):
    try:
        msg = fn()
        print(f"{OK} {label}" + (f"  →  {msg}" if msg else ""))
    except Exception as e:
        print(f"{FAIL} {label}  →  {type(e).__name__}: {e}")
        errors.append(label)


print("=" * 70)
print("① 依赖包版本")
print("=" * 70)


def versions():
    import matplotlib
    import numpy
    import pandas
    import scipy
    import surprise

    for name, mod in [
        ("python", sys),
        ("numpy", numpy),
        ("pandas", pandas),
        ("scipy", scipy),
        ("matplotlib", matplotlib),
        ("scikit-surprise", surprise),
    ]:
        v = sys.version.split()[0] if name == "python" else mod.__version__
        print(f"    {name:<18} {v}")
    return f"surprise {surprise.__version__}"


check("包版本", versions)

print()
print("=" * 70)
print("② 数据文件")
print("=" * 70)

# ---- MovieLens 100K ----
u_data = os.path.join(DATA, "ml-100k", "u.data")
u_user = os.path.join(DATA, "ml-100k", "u.user")


def ml100k():
    import pandas as pd

    # u.data: tab 分隔，无表头
    d = pd.read_csv(
        u_data, sep="\t", names=["user_id", "movie_id", "rating", "timestamp"]
    )
    # u.user: '|' 分隔，无表头；zip_code 必须当字符串
    u = pd.read_csv(
        u_user,
        sep="|",
        names=["user_id", "age", "gender", "occupation", "zip_code"],
        dtype={"zip_code": str},
    )
    assert d.shape == (100000, 4), d.shape
    assert u.shape == (943, 5), u.shape
    assert d.rating.min() >= 1 and d.rating.max() <= 5
    assert u.zip_code.str.len().max() <= 10
    return f"u.data {d.shape} / u.user {u.shape} / rating ∈ [{d.rating.min()},{d.rating.max()}]"


check("MovieLens 100K 读取", ml100k)

# ---- MovieLens 1M ----
r_1m = os.path.join(DATA, "ml-1m", "ratings.dat")
m_1m = os.path.join(DATA, "ml-1m", "movies.dat")


def ml1m():
    import pandas as pd

    r = pd.read_csv(
        r_1m,
        sep="::",
        engine="python",
        names=["user_id", "movie_id", "rating", "timestamp"],
    )
    m = pd.read_csv(
        m_1m,
        sep="::",
        engine="python",
        names=["movie_id", "title", "genres"],
        encoding="latin-1",
    )
    assert r.shape == (1000209, 4), r.shape
    assert m.shape == (3883, 3), m.shape
    return f"ratings.dat {r.shape} / movies.dat {m.shape}"


check("MovieLens 1M 读取", ml1m)

print()
print("=" * 70)
print("③ Surprise 载入 + 训练（验证编译扩展能跑）")
print("=" * 70)


def surprise_load():
    import pandas as pd
    from surprise import Dataset, Reader

    d = pd.read_csv(
        u_data, sep="\t", names=["user_id", "movie_id", "rating", "timestamp"]
    )
    reader = Reader(rating_scale=(1, 5))
    data = Dataset.load_from_df(d[["user_id", "movie_id", "rating"]], reader)
    trainset = data.build_full_trainset()
    return f"trainset: {trainset.n_users} users × {trainset.n_items} items, {trainset.n_ratings} ratings"


check("load_from_df + build_full_trainset", surprise_load)


def surprise_fit():
    import pandas as pd
    from surprise import SVD, Dataset, Reader

    d = pd.read_csv(
        u_data, sep="\t", names=["user_id", "movie_id", "rating", "timestamp"]
    ).head(5000)
    reader = Reader(rating_scale=(1, 5))
    data = Dataset.load_from_df(d[["user_id", "movie_id", "rating"]], reader)
    trainset = data.build_full_trainset()
    algo = SVD(n_factors=10, random_state=42)
    algo.fit(trainset)
    pred = algo.predict(1, 50)
    return f"SVD 拟合 OK，示例预测 r_ui={pred.est:.3f}"


check("SVD 拟合（5000 条样本）", surprise_fit)

print()
print("=" * 70)
print("④ Q3 用的 SQL 环境")
print("=" * 70)


def sqlite_check():
    con = sqlite3.connect(":memory:")
    cur = con.cursor()
    cur.execute(
        "CREATE TABLE t(a INT, b TEXT)"
    )
    cur.execute("INSERT INTO t VALUES (1,'x'),(2,'y')")
    # 关键：确认窗口函数与 CTE 都可用（Q3 不能用窗口函数，但本机要能验证别人的答案）
    cur.execute("SELECT a, ROW_NUMBER() OVER (ORDER BY a) FROM t")
    rows = cur.fetchall()
    con.close()
    return f"sqlite3 {sqlite3.sqlite_version}（窗口函数可用）rows={rows}"


check("sqlite3", sqlite_check)

print()
print("=" * 70)
if errors:
    print(f"{FAIL} 有 {len(errors)} 项未通过：{errors}")
    sys.exit(1)
print(f"{OK} 全部通过 —— 环境就绪，可以开始写作业了")
print("=" * 70)
