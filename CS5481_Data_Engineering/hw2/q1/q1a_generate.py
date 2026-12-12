"""Build, verify and plot 20 synthetic movie-rating records."""

import matplotlib.pyplot as plt
import pandas as pd

RECORDS = [
    # user_id, movie_id, rating, timestamp
    (1, 101, 5, 1704096000),
    (1, 102, 4, 1704182400),
    (1, 103, 3, 1704268800),
    (1, 104, 2, 1704355200),
    (2, 101, 4, 1704441600),
    (2, 102, 5, 1704528000),
    (2, 104, 4, 1704614400),
    (2, 105, 1, 1704700800),
    (3, 101, 3, 1704787200),
    (3, 103, 5, 1704873600),
    (3, 105, 2, 1704960000),
    (3, 106, 4, 1705046400),
    (4, 102, 3, 1705132800),
    (4, 103, 4, 1705219200),
    (4, 104, 5, 1705305600),
    (4, 106, 1, 1705392000),
    (5, 101, 2, 1705478400),
    (5, 104, 3, 1705564800),
    (5, 105, 5, 1705651200),
    (5, 106, 2, 1705737600),
]

df = pd.DataFrame(RECORDS, columns=["user_id", "movie_id", "rating", "timestamp"])
df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", utc=True)

# --- checks ---
assert len(df) == 20, f"expected 20 records, got {len(df)}"
assert df["rating"].between(1, 5).all(), "rating outside 1..5"
assert df["rating"].dtype.kind == "i", "rating must be an integer"
assert not df.duplicated(["user_id", "movie_id"]).any(), "duplicated (user_id, movie_id)"
assert df["user_id"].nunique() >= 5 and df["movie_id"].nunique() >= 5

# --- plot ---
counts = df["rating"].value_counts().sort_index()
fig, ax = plt.subplots(figsize=(6, 4))
bars = ax.bar(counts.index, counts.values, color="#66a6ff", edgecolor="white")

ax.set_title("Rating distribution (n = 20)")
ax.set_xlabel("rating")
ax.set_ylabel("count")
ax.set_xticks([1, 2, 3, 4, 5])
ax.set_ylim(0, counts.max() + 1)
ax.bar_label(bars, padding=2)
ax.grid(axis="y", alpha=0.3)
ax.spines[["top", "right"]].set_visible(False)

fig.tight_layout()
fig.savefig("rating_distribution.png", dpi=150)

print(df)
print(f"\nrecords: {len(df)} | users: {df['user_id'].nunique()} | movies: {df['movie_id'].nunique()}")
print(f"rating range: {df['rating'].min()} ~ {df['rating'].max()}")
