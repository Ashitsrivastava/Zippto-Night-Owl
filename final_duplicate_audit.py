
import pandas as pd

df = pd.read_csv("data/processed/orders_city_cleaned.csv")

print("Dataset loaded:", len(df))

# Normalize timestamps separately
app_mask = df["source_system"].eq("app")
legacy_mask = df["source_system"].eq("legacy_pos")

app_time = (
    pd.to_datetime(df.loc[app_mask, "created_at"], errors="coerce")
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

legacy_time = pd.to_datetime(
    df.loc[legacy_mask, "created_at"],
    errors="coerce",
    utc=True
)

# Use object dtype to safely combine timezone-aware timestamps
normalized_time = pd.Series(
    pd.NaT, index=df.index, dtype="object"
)

normalized_time.loc[app_mask] = app_time
normalized_time.loc[legacy_mask] = legacy_time

df["created_at_utc"] = normalized_time

# Duplicate records
duplicates = df[
    df.duplicated("order_id", keep=False)
].copy()

print("\n========== DUPLICATE GROUP AUDIT ==========")

group_sizes = duplicates.groupby("order_id").size()

print("Duplicate groups:", len(group_sizes))
print("Duplicate rows:", len(duplicates))
print("Groups with more than 2 rows:", (group_sizes > 2).sum())
print("Maximum rows per order ID:", group_sizes.max())

# Compare all important fields
check_columns = [
    col for col in df.columns
    if col not in ["order_id", "created_at", "source_system"]
]

print("\n========== ALL FIELD MISMATCHES ==========")

for col in check_columns:
    differences = duplicates.groupby("order_id")[col].nunique(
        dropna=False
    )
    print(f"{col}: {(differences > 1).sum()}")

print("\n========== SOURCE PATTERNS ==========")

source_patterns = duplicates.groupby("order_id")[
    "source_system"
].agg(lambda x: " + ".join(sorted(x.astype(str))))

print(source_patterns.value_counts())

print("\n========== EXACT ROW CHECK ==========")
print("Complete duplicate rows:", df.duplicated().sum())

print("\nDUPLICATE AUDIT COMPLETE")
