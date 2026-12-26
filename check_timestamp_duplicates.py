
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw/extracted/orders.csv")

print("Loading orders dataset...")

df = pd.read_csv(DATA_PATH)

print("Total rows:", len(df))

# Separate app and legacy records
app = df[df["source_system"] == "app"].copy()
legacy = df[df["source_system"] == "legacy_pos"].copy()

# App timestamps are assumed to be IST
app["created_at_utc"] = (
    pd.to_datetime(app["created_at"], errors="coerce")
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

# Legacy timestamps are assumed to be UTC
legacy["created_at_utc"] = pd.to_datetime(
    legacy["created_at"],
    errors="coerce",
    utc=True
)

# Combine records
normalized = pd.concat([app, legacy], ignore_index=True)

# Investigate duplicate order IDs
duplicates = normalized[
    normalized.duplicated("order_id", keep=False)
].copy()

summary = duplicates.groupby("order_id").agg(
    rows=("order_id", "size"),
    timestamp_variations=("created_at_utc", "nunique"),
    sources=("source_system", "nunique"),
    statuses=("status", "nunique"),
    gmv_values=("gmv", "nunique")
)

print("\n========== TIMESTAMP NORMALIZATION ==========")

print("Duplicate groups:", len(summary))

print(
    "Matching timestamps:",
    (summary["timestamp_variations"] == 1).sum()
)

print(
    "Different timestamps:",
    (summary["timestamp_variations"] > 1).sum()
)

print(
    "Different source systems:",
    (summary["sources"] > 1).sum()
)

print(
    "Missing timestamps:",
    duplicates["created_at_utc"].isna().sum()
)

print("\n========== REMAINING CONFLICTS ==========")

conflicts = summary[
    summary["timestamp_variations"] > 1
]

print(conflicts.head(20))

print("\n========== SAMPLE NORMALIZED RECORDS ==========")

print(
    normalized[
        ["order_id", "source_system", "created_at",
         "created_at_utc"]
    ].head(10).to_string(index=False)
)

print("\nINVESTIGATION COMPLETE")
