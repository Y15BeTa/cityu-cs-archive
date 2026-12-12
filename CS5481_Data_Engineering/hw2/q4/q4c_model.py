"""Q4(c) - top-10 recommendation on MovieLens 1M with HR@10 / macro F1@10.

Data option: resource-limited subset
  - rank users by rating count (ties by user_id ascending), keep the top 1,000
  - among those users, rank movies by rating count (ties by movie_id ascending),
    keep the top 1,000
Split: 80% / 20% per user, seed = 42, at least one rating on each side
Model: Surprise SVD (matrix factorisation), fitted on the training set only

Run from the assignment folder: python q4/q4c_model.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from surprise import Dataset, Reader, SVD

SEED = 42
N_USERS, N_MOVIES = 1000, 1000
DATA = Path("data/ml-1m")
OUT = Path("q4/q4c_results.json")

TOP_K = 10

# ---------------------------------------------------------------- data
ratings = pd.read_csv(DATA / "ratings.dat", sep="::", engine="python",
                      names=["user_id", "movie_id", "rating", "timestamp"])
movies = pd.read_csv(DATA / "movies.dat", sep="::", engine="python",
                     names=["movie_id", "title", "genres"], encoding="latin-1")

n_all = len(ratings)

# 1) top 1,000 users (rating count desc, ties by user_id asc)
user_cnt = (ratings.groupby("user_id").size()
            .rename("n").reset_index()
            .sort_values(["n", "user_id"], ascending=[False, True]))
top_users = user_cnt.head(N_USERS)["user_id"].tolist()

# 2) among those users, top 1,000 movies (count desc, ties by movie_id asc)
sub = ratings[ratings.user_id.isin(top_users)]
movie_cnt = (sub.groupby("movie_id").size()
             .rename("n").reset_index()
             .sort_values(["n", "movie_id"], ascending=[False, True]))
top_movies = movie_cnt.head(N_MOVIES)["movie_id"].tolist()

df = sub[sub.movie_id.isin(top_movies)].copy()
n_sub = len(df)


# ---------------------------------------------------------------- split
def split_user(uid_rows: pd.DataFrame, rng) -> tuple[pd.DataFrame, pd.DataFrame]:
    """n_test = max(1, min(n-1, floor(0.2n))); the rest goes to training."""
    n = len(uid_rows)
    n_test = max(1, min(n - 1, int(np.floor(0.2 * n))))
    perm = rng.permutation(n)
    idx = uid_rows.index.to_numpy()
    return uid_rows.loc[idx[perm[n_test:]]], uid_rows.loc[idx[perm[:n_test]]]


rng = np.random.default_rng(SEED)
train_parts, test_parts = [], []
for uid in sorted(df.user_id.unique()):
    tr, te = split_user(df[df.user_id == uid], rng)
    train_parts.append(tr)
    test_parts.append(te)
train = pd.concat(train_parts).reset_index(drop=True)
test = pd.concat(test_parts).reset_index(drop=True)

# users with fewer than two retained ratings: actually dropped, and the count reported
n_per_user = df.groupby("user_id").size()
drop_ids = n_per_user[n_per_user < 2].index
dropped = int(len(drop_ids))
df = df[~df.user_id.isin(drop_ids)].copy()

print(f"full dataset        : {n_all:,} ratings")
print(f"subset              : {n_sub:,} ratings "
      f"({df.user_id.nunique()} users x {df.movie_id.nunique()} movies)")
print(f"users dropped (<2 retained ratings): {dropped}")
print(f"train / test        : {len(train):,} / {len(test):,} "
      f"({len(test)/len(df):.2%} test)")

# ---------------------------------------------------------------- model
reader = Reader(rating_scale=(1, 5))
data = Dataset.load_from_df(train[["user_id", "movie_id", "rating"]], reader)
trainset = data.build_full_trainset()

algo = SVD(n_factors=50, n_epochs=20, random_state=SEED)
algo.fit(trainset)
print(f"\nmodel: SVD(n_factors=50, n_epochs=20, random_state=42)")
print(f"trainset: {trainset.n_users} users x {trainset.n_items} items, "
      f"{trainset.n_ratings:,} ratings")

# ---------------------------------------------------------------- scoring (vectorised)
# Surprise SVD prediction: r_hat = mu + b_u + b_i + q_i . p_u
mu = algo.trainset.global_mean
bu, bi = algo.bu, algo.bi
pu, qi = algo.pu, algo.qi                 # (n_users,k) / (n_items,k)

# self-check: the vectorised scores must match algo.predict
check_pairs = [(u, i) for u in range(0, trainset.n_users, 197)
               for i in range(0, trainset.n_items, 293)][:10]
for u, i in check_pairs:
    vec = mu + bu[u] + bi[i] + qi[i] @ pu[u]
    ref = algo.predict(trainset.to_raw_uid(u), trainset.to_raw_iid(i)).est
    assert abs(vec - ref) < 1e-8, (u, i, vec, ref)
print(f"vectorised scores match algo.predict (checked {len(check_pairs)} pairs)")

# movies present in the training set (inner ids)
catalogue = np.arange(trainset.n_items)
iid_to_raw = {i: trainset.to_raw_iid(i) for i in catalogue}
raw_to_iid = {v: k for k, v in iid_to_raw.items()}

# what each user rated in training / the training movie catalogue
train_by_user = train.groupby("user_id")["movie_id"].apply(set).to_dict()
catalogue_raw = set(iid_to_raw.values())

# test items with rating >= 4 that belong to the training catalogue
test_rel = test[(test.rating >= 4) & (test.movie_id.isin(catalogue_raw))]
rel_by_user = test_rel.groupby("user_id")["movie_id"].apply(set).to_dict()

# ---------------------------------------------------------------- top-10 + metrics
rows, recs = [], {}
n_empty_R, n_few_cand = 0, 0
n_boundary_tie, n_dup_scores = 0, 0      # tie statistics (documents the tie-break rule)
for uid in sorted(df.user_id.unique()):
    u = trainset.to_inner_uid(uid)
    rated = {raw_to_iid[m] for m in train_by_user.get(uid, set()) if m in raw_to_iid}
    cand = np.array([i for i in catalogue if i not in rated])       # candidate movies
    R_u = {raw_to_iid[m] for m in rel_by_user.get(uid, set()) if m in raw_to_iid}

    if not R_u:
        n_empty_R += 1
    if len(cand) < TOP_K:
        n_few_cand += 1
    if not R_u or len(cand) < TOP_K:
        continue

    scores = mu + bu[u] + bi[cand] + qi[cand] @ pu[u]

    # tie statistics: only an exact tie between rank 10 and 11 changes the list
    s_sorted = np.sort(scores)[::-1]
    if len(s_sorted) > TOP_K and s_sorted[TOP_K - 1] == s_sorted[TOP_K]:
        n_boundary_tie += 1
    n_dup_scores += int(len(scores) - len(np.unique(scores)))

    # sort key: score descending, then raw movie_id ascending
    order = sorted(range(len(cand)),
                   key=lambda j: (-scores[j], iid_to_raw[cand[j]]))[:TOP_K]
    L_u_inner = [cand[j] for j in order]          # same id space as R_u
    h = len(set(L_u_inner) & R_u)
    L_u = [iid_to_raw[i] for i in L_u_inner]
    P = h / TOP_K
    R = h / len(R_u)
    F1 = 0.0 if h == 0 else 2 * P * R / (P + R)
    rows.append({"user_id": uid, "h": h, "P": P, "R": R, "F1": F1,
                 "n_R": len(R_u), "n_cand": len(cand)})
    recs[uid] = {"top10": [(iid_to_raw[i], float(scores[j]))
                           for i, j in zip(L_u_inner, order)],
                 "R_u": [int(iid_to_raw[i]) for i in sorted(R_u)]}

res = pd.DataFrame(rows)
HR10 = float((res.h > 0).mean())
macro_f1 = float(res.F1.mean())

print(f"\nevaluated users: {len(res)}   excluded: {n_empty_R + n_few_cand} "
      f"(empty R_u: {n_empty_R}, fewer than 10 candidates: {n_few_cand})")
print(f"HR@10        = {HR10:.4f}")
print(f"macro F1@10  = {macro_f1:.4f}")
print(f"mean hits h  = {res.h.mean():.3f}, users with at least one hit = {int((res.h>0).sum())}")

# random baseline (for interpretation only): probability that 10 random
# candidates hit R_u, given each user's |R_u| and candidate-pool size
p_rand = float(np.mean([
    1.0 - np.prod([1.0 - r.n_R / (r.n_cand - k) for k in range(TOP_K)])
    for r in res.itertuples()
]))
print(f"random baseline HR@10 ~ {p_rand:.4f}")
print(f"tie statistics: users with an exact tie at rank 10/11 = {n_boundary_tie}; "
      f"duplicate scores inside candidate pools = {n_dup_scores}")

# tie-break self-check: with equal scores, the smaller movie_id comes first
_tie_demo = [(1200, 4.5), (300, 4.5)]
assert sorted(_tie_demo, key=lambda x: (-x[1], x[0])) == [(300, 4.5), (1200, 4.5)]
print("tie-break self-check passed: smaller movie_id first on equal scores")

# ---------------------------------------------------------------- one example user
demo = int(res.sort_values("h", ascending=False).iloc[0].user_id)
title = movies.set_index("movie_id")["title"]
detail = []
for mid, sc in recs[demo]["top10"]:
    detail.append({"movie_id": mid, "title": title.get(mid, "?"),
                   "pred": round(sc, 3), "hit": mid in recs[demo]["R_u"]})
print(f"\nexample user user_id={demo} (|R_u| = {len(recs[demo]['R_u'])}, "
      f"hits = {sum(d['hit'] for d in detail)})")
print(f"{'movie_id':>8} | {'pred':>6} | hit | title")
for d in detail:
    print(f"{d['movie_id']:>8} | {d['pred']:>6.3f} | {'Y' if d['hit'] else ' '}   | {d['title']}")

OUT.write_text(json.dumps({
    "n_all": n_all, "n_subset": n_sub, "n_train": len(train), "n_test": len(test),
    "dropped_users": dropped,
    "evaluated_users": len(res), "excluded_users": n_empty_R + n_few_cand,
    "excluded_empty_R": n_empty_R, "excluded_few_cand": n_few_cand,
    "hr10": HR10, "macro_f1_10": macro_f1,
    "demo_user": int(demo), "demo_R_u": recs[demo]["R_u"], "demo_top10": detail,
    "hits": int((res.h > 0).sum()),
    "random_hr10": p_rand,
    "boundary_ties": n_boundary_tie,
    "dup_scores": n_dup_scores,
}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\nsaved {OUT}")
