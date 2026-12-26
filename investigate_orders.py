
import pandas as pd
from pathlib import Path

path = Path("data/raw/extracted/orders.csv")
df = pd.read_csv(path)

# 1. Duplicate order IDs
duplicates = df[df.duplicated("order_id", keep=False)]

print("\n========== DUPLICATE ORDER ANALYSIS ==========")

print("Total rows with duplicate IDs:", len(duplicates))
print("Unique duplicated IDs:", duplicates["order_id"].nunique())

# 2. Check whether duplicate IDs have conflicting values
summary = duplicates.groupby("order_id").agg(
    rows=("order_id", "size"),
    statuses=("status", "nunique"),
    gmv_values=("gmv", "nunique"),
    timestamps=("created_at", "nunique"),
    customers=("customer_id", "nunique")
)

print("\n========== DUPLICATE GROUP SUMMARY ==========")
print(summary.describe())

print("\nConflicting statuses:", (summary["statuses"] > 1).sum())
print("Different GMV values:", (summary["gmv_values"] > 1).sum())
print("Different timestamps:", (summary["timestamps"] > 1).sum())
print("Different customers:", (summary["customers"] > 1).sum())

# 3. Show 10 sample duplicate IDs
sample_ids = summary.index[:10]

print("\n========== SAMPLE DUPLICATE RECORDS ==========")
print(
    duplicates[duplicates["order_id"].isin(sample_ids)]
    .sort_values("order_id")
    .to_string(index=False)
)

# 4. Negative GMV investigation
print("\n========== NEGATIVE GMV BY STATUS ==========")
print(df[df["gmv"] < 0]["status"].value_counts())

# 5. Test orders by status
print("\n========== TEST ORDERS BY STATUS ==========")
print(pd.crosstab(df["is_test"], df["status"]))

print("\n========== INVESTIGATION COMPLETE ==========")
