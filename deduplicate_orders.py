
import pandas as pd
from pathlib import Path

# Input and output paths
input_file = Path("data/processed/orders_city_cleaned.csv")
output_file = Path("data/processed/orders_clean.csv")

df = pd.read_csv(input_file)

print("Original rows:", len(df))
print("Unique order IDs:", df["order_id"].nunique())

# Prefer app records over legacy_pos records
df["source_priority"] = df["source_system"].map({
    "app": 1,
    "legacy_pos": 2
}).fillna(3)

# Stable sorting preserves original order when priorities are equal
df = df.sort_values(
    by=["source_priority"],
    kind="stable"
)

# Keep one record per order ID
clean = df.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

# Remove helper column
clean = clean.drop(columns=["source_priority"])

# Save
output_file.parent.mkdir(parents=True, exist_ok=True)
clean.to_csv(output_file, index=False)

print("\n========== DEDUPLICATION SUMMARY ==========")
print("Original rows:", len(df))
print("Cleaned rows:", len(clean))
print("Rows removed:", len(df) - len(clean))
print("Unique order IDs:", clean["order_id"].nunique())
print("Remaining duplicate IDs:", clean["order_id"].duplicated().sum())
print("Saved to:", output_file)
