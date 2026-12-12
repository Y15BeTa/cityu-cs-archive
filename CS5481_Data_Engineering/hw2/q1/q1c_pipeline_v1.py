"""Q1(c) - MovieLens 100K ratings x user metadata -> Surprise Dataset.

This is the first version produced by the LLM from the prompt (kept as the
"original code" required by the assignment).

Run from the assignment folder: python q1/q1c_pipeline_v1.py
"""

import pandas as pd
from surprise import Dataset, Reader

RATINGS = "data/ml-100k/u.data"
USERS = "q1b_clean_users.csv"
COLS = ["user_id", "movie_id", "rating", "timestamp"]
FULL = ["user_id", "movie_id", "rating", "timestamp",
        "age", "gender", "occupation", "zip_code"]


def rule(title):
    print(f"\n=== {title} ===")


# ---------- step 1: read u.data (tab separated, no header) ----------
raw = pd.read_csv(RATINGS, sep="\t", names=COLS,
                  dtype={"user_id": "int64", "movie_id": "int64",
                         "rating": "int64", "timestamp": "int64"})
rule("a) raw u.data")
print(f"shape: {raw.shape}")
print(f"columns: {list(raw.columns)}")

# ---------- step 2: keep only the 20 users of the metadata table ----------
meta = pd.read_csv(USERS, dtype={"zip_code": "str"})
users20 = sorted(meta["user_id"].tolist())
sub = raw[raw["user_id"].isin(users20)].copy()

rule("b) filter the 20 users")
print(f"ratings kept: {len(sub)} rows, {sub['user_id'].nunique()} distinct users")
no_rating = sorted(set(users20) - set(sub["user_id"]))
print(f"users with no rating: {no_rating if no_rating else 'none'}")

# ---------- step 3: join the metadata (1:1, user_id is unique) ----------
before = len(sub)
integrated = sub.merge(meta, on="user_id", how="inner", validate="many_to_one")

rule("c) join cardinality")
print(f"before join: {before} rows")
print(f"after  join: {len(integrated)} rows")
print(f"equal: {before == len(integrated)}")
if before != len(integrated):
    raise SystemExit("join changed the row count - metadata user_id is not unique")

rule("d) missing-value checks")
for col in ["user_id", "movie_id", "rating"]:
    print(f"NA in {col}: {int(integrated[col].isna().sum())}")

# ---------- table (i): integrated table ----------
rule("e) table (i) - integrated")
print(f"shape: {integrated.shape}")
print(f"columns: {list(integrated.columns)}")
print(integrated[FULL].head().to_string(index=False))

# ---------- step 4: table (ii), exactly three columns in fixed order ----------
triplets = integrated[["user_id", "movie_id", "rating"]].copy()

rule("f) table (ii) - triplets for Surprise")
print(f"shape: {triplets.shape}")
print(f"columns: {list(triplets.columns)}")
print(triplets.head().to_string(index=False))

rule("h) dtypes of table (ii)")
print(triplets.dtypes.to_string())
print(f"any NA: {bool(triplets.isna().any().any())}")

# ---------- step 5: load into Surprise ----------
reader = Reader(rating_scale=(1, 5))
data = Dataset.load_from_df(triplets, reader)

rule("g) Surprise Dataset")
print(f"reader.rating_scale: {reader.rating_scale}")
print(f"Dataset object: {type(data).__name__}")
trainset = data.build_full_trainset()
print(f"n_users: {trainset.n_users}, n_items: {trainset.n_items}, "
      f"n_ratings: {trainset.n_ratings}")
print(f"rating range in trainset: {trainset.rating_scale}")

print("\nDONE - no model was trained.")
