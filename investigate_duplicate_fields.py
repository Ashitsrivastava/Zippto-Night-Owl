
import pandas as pd
from pathlib import Path

df = pd.read_csv("data/raw/extracted/orders.csv")

print("\n========== SOURCE DISTRIBUTION ==========")
print(df["source_system"].value_counts(dropna=False))

# Normalize timestamps
app = df[df["source_system"] == "app"].copy()
legacy = df[df["source_system"] == "legacy_pos"].copy()

app["created_at_utc"] = (
    pd.to_datetime(app["created_at"], errors="coerce")
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

legacy["created_at_utc"] = pd.to_datetime(
    legacy["created_at"], errors="coerce", utc=True
)

normalized = pd.concat([app, legacy], ignore_index=True)

duplicates = normalized[
    normalized.duplicated("order_id", keep=False)
].copy()

print("\n========== SOURCE COMBINATIONS ==========")

source_groups = duplicates.groupby("order_id")[
    "source_system"
].agg(lambda x: " + ".join(sorted(x.astype(str))))

print(source_groups.value_counts())

# Compare duplicate fields
check_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test",
    "created_at_utc"
]

print("\n========== FIELD MISMATCHES ==========")

for col in check_columns:
    variation = duplicates.groupby("order_id")[col].nunique(
        dropna=False
    )
    print(f"{col}: {(variation > 1).sum()} groups differ")

print("\n========== CITY VARIATIONS ==========")

duplicates["city_normalized"] = (
    duplicates["city"].astype("string").str.strip().str.lower()
)

city_variation = duplicates.groupby("order_id")[
    "city_normalized"
].nunique(dropna=False)

print("Groups with city variations:", (city_variation > 1).sum())

print("\n========== INVESTIGATION COMPLETE ==========")
