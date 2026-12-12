"""Q1(b) - clean the dirty user table (code produced by the LLM, run as-is).

Four operations:
  1) drop duplicates (keep the first occurrence of each user_id)
  2) standardise occupation (strip + lowercase)
  3) impute missing values: age by median, gender by mode (rationale in the notebook)
  4) one-hot encode gender and occupation

Hard constraints: user_id unchanged, output still contains users 1..20,
zip_code stays a string.

Run from the assignment folder: python q1/q1b_clean_users.py
"""

import pandas as pd

RAW = "q1b_dirty_users.csv"
OUT = "q1b_clean_users.csv"
COLS = ["user_id", "age", "gender", "occupation", "zip_code"]

# ---------- 0. read (zip_code must be str, otherwise 05201 -> 5201) ----------
raw = pd.read_csv(RAW, dtype={"zip_code": "str"})
print("=== input ===")
print(f"rows: {len(raw)}")
print(f"missing values:\n{raw.isna().sum().to_string()}")
print()

df = raw.copy()

# ---------- 1. drop duplicates ----------
before = len(df)
df = df.drop_duplicates(subset="user_id", keep="first").reset_index(drop=True)
print(f"=== de-duplication ===\n{before} -> {len(df)} rows "
      f"(the copies of users 5 and 6 are removed)\n")

# ---------- 2. standardise occupation ----------
df["occupation"] = df["occupation"].str.strip().str.lower()
print("=== occupation standardisation ===")
print(f"user 4: {raw.loc[raw.user_id == 4, 'occupation'].iat[0]!r} -> "
      f"{df.loc[df.user_id == 4, 'occupation'].iat[0]!r}")
print(f"all lowercase: {df['occupation'].str.islower().all()}\n")

# ---------- 3. missing values ----------
age_fill = int(round(df["age"].median()))
gender_fill = df["gender"].mode().iat[0]
print("=== imputation ===")
print(f"age    median = {age_fill} -> fills user "
      f"{df.loc[df['age'].isna(), 'user_id'].tolist()}")
print(f"gender mode   = {gender_fill!r} -> fills user "
      f"{df.loc[df['gender'].isna(), 'user_id'].tolist()}")
df["age"] = df["age"].fillna(age_fill).astype("int64")
df["gender"] = df["gender"].fillna(gender_fill)
print()

# ---------- 4. categorical encoding ----------
gender_dummies = pd.get_dummies(df["gender"], prefix="gender").astype("int8")
occ_dummies = pd.get_dummies(df["occupation"], prefix="occ").astype("int8")
df = pd.concat([df, gender_dummies, occ_dummies], axis=1).sort_values("user_id")
df = df.reset_index(drop=True)

print("=== categorical encoding (one-hot) ===")
print(f"gender columns: {list(gender_dummies.columns)}")
print(f"occupation columns: {len(occ_dummies.columns)} -> {list(occ_dummies.columns)}")
print()

df.to_csv(OUT, index=False)

# ---------- 5. self-check ----------
print("=== checks ===")
print(f"rows == 20              : {len(df) == 20} (actual {len(df)})")
print(f"user_id is exactly 1..20: {sorted(df['user_id']) == list(range(1, 21))}")
print(f"user_id not renumbered  : {df['user_id'].tolist() == list(range(1, 21))}")
print(f"no missing values       : {int(df[COLS].isna().sum().sum()) == 0}")
print(f"zip_code still str      : {df['zip_code'].dtype}, e.g. {df['zip_code'].head(3).tolist()}")
print(f"leading zero preserved  : {'05201' in set(df['zip_code'])}")
print()
print("=== first 5 rows of the cleaned table ===")
print(df[["user_id", "age", "gender", "occupation", "zip_code",
          "gender_F", "gender_M"]].head().to_string(index=False))
print(f"\n(full table: {df.shape[0]} rows x {df.shape[1]} columns, written to {OUT})")
