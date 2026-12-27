import pandas as pd

FILE = "data/raw/extracted/orders.csv"

print("Loading original raw dataset...")

df = pd.read_csv(FILE)

print("\n========== RAW DATA AUDIT ==========")

print("Total raw rows:", len(df))
print("Unique order IDs:", df["order_id"].nunique())
print("Duplicate order ID rows:", df["order_id"].duplicated().sum())
print("Duplicate complete rows:", df.duplicated().sum())

print("\n========== SOURCE SYSTEM ==========")
print(df["source_system"].value_counts(dropna=False))

print("\n========== TEST ORDERS ==========")
print(df["is_test"].value_counts(dropna=False))

print("\n========== CITY SPELLINGS ==========")
print(df["city"].value_counts(dropna=False))

print("\n========== STATUS DISTRIBUTION ==========")
print(df["status"].value_counts(dropna=False))

print("\n========== TIMESTAMP FORMAT ==========")

utc_rows = df["created_at"].astype(str).str.contains(
    r"Z$|[+-]\d{2}:\d{2}$",
    regex=True
)

print("Rows with explicit timezone suffix:", utc_rows.sum())
print("Rows without explicit timezone suffix:", (~utc_rows).sum())

print("\n========== SOURCE-WISE TIMESTAMPS ==========")

print(
    df.assign(explicit_timezone=utc_rows)
    .groupby(["source_system", "explicit_timezone"])
    .size()
)

print("\n========== AUDIT COMPLETE ==========")
print("\n========== TEST ORDER DUPLICATE CHECK ==========")

test_df = df[
    df["is_test"].astype(str).str.strip().str.lower().isin(
        ["true", "1", "yes"]
    )
]

print("Raw test rows:", len(test_df))
print("Unique test order IDs:", test_df["order_id"].nunique())
print("Duplicate test rows:", test_df["order_id"].duplicated().sum())

print("\nTest orders by status:")
print(test_df["status"].value_counts())

print("\nTest rows by source:")
print(test_df["source_system"].value_counts())