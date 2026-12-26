
import pandas as pd

df = pd.read_csv("data/raw/extracted/orders.csv")

duplicates = df[
    df.duplicated("order_id", keep=False)
].copy()

# Normalize city names for comparison
duplicates["city_clean"] = (
    duplicates["city"]
    .astype("string")
    .str.strip()
    .str.lower()
)

# Find order IDs with different city values
city_groups = duplicates.groupby("order_id").agg(
    city_count=("city_clean", "nunique"),
    city_values=("city", lambda x: " | ".join(
        sorted(x.dropna().astype(str).unique())
    ))
)

variations = city_groups[city_groups["city_count"] > 1]

print("\n========== CITY VARIATION SUMMARY ==========")
print("Affected order groups:", len(variations))

print("\n========== CITY VALUE PAIRS ==========")
print(variations["city_values"].value_counts().head(30))

print("\n========== RAW UNIQUE CITY VALUES ==========")
print(sorted(df["city"].dropna().astype(str).unique()))

print("\n========== SAMPLE AFFECTED ORDERS ==========")
print(
    duplicates[
        duplicates["order_id"].isin(variations.index)
    ][["order_id", "city", "source_system"]]
    .head(30).to_string(index=False)
)

print("\nINVESTIGATION COMPLETE")
