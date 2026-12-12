"""Q1(b) - build the dirty user table (22 rows) from MovieLens 100K u.user.

This step is deterministic student work, not an LLM task: the four rules are
fixed, so ten lines of pandas reproduce them exactly.

Run from the assignment folder: python q1/q1b_make_dirty.py
"""

import pandas as pd

COLS = ["user_id", "age", "gender", "occupation", "zip_code"]
RAW = "data/ml-100k/u.user"
OUT = "q1b_dirty_users.csv"

# zip_code must be read as text, otherwise leading zeros (05201, 01002) are lost
u = pd.read_csv(RAW, sep="|", names=COLS, dtype={"zip_code": "str"})

dirty = u.head(20).copy()                      # first 20 rows, ordered by user_id
dirty["age"] = dirty["age"].astype("Float64")  # allow missing values
dirty["gender"] = dirty["gender"].astype("string")

# Rule 1: age of user 1 and 2 -> missing
dirty.loc[dirty["user_id"].isin([1, 2]), "age"] = pd.NA
# Rule 2: gender of user 3 -> missing
dirty.loc[dirty["user_id"] == 3, "gender"] = pd.NA
# Rule 3: occupation of user 4 -> capitalise the first letter
m4 = dirty["user_id"] == 4
dirty.loc[m4, "occupation"] = dirty.loc[m4, "occupation"].str.capitalize()

# Rule 4: append exact copies of users 5 and 6
copies = dirty[dirty["user_id"].isin([5, 6])]
dirty = pd.concat([dirty, copies], ignore_index=True)

dirty.to_csv(OUT, index=False)

print(f"wrote {OUT}: {len(dirty)} rows (20 + 2 duplicate rows)")
print(f"missing values: {dirty.isna().sum().to_dict()}")
print(f"duplicated user_id: {sorted(dirty['user_id'][dirty['user_id'].duplicated()].tolist())}")
print()
print(dirty.to_string(index=False))
