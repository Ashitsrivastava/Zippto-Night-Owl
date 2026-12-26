
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw/extracted")
df = pd.read_csv(DATA_PATH / "orders.csv")

print("\n========== ORDER STATUS ==========")
print(df["status"].value_counts(dropna=False))

print("\n========== DUPLICATE CHECK ==========")
print("Duplicate complete rows:", df.duplicated().sum())
print("Duplicate order ID rows:",
      df["order_id"].duplicated(keep=False).sum())
print("Unique duplicated order IDs:",
      df.loc[df["order_id"].duplicated(keep=False),
             "order_id"].nunique())

print("\n========== MISSING DELIVERY TIME BY STATUS ==========")
print(pd.crosstab(
    df["status"],
    df["delivered_minutes"].isna(),
    margins=True
))

print("\n========== TEST ORDERS ==========")
print(df["is_test"].value_counts(dropna=False))

print("\n========== CITY VALUES ==========")
print(df["city"].value_counts(dropna=False))

print("\n========== DATE VALIDATION ==========")
dates = pd.to_datetime(
    df["created_at"],
    format="mixed",
    utc=True,
    errors="coerce"
)
print("Invalid dates:", dates.isna().sum())
print("Earliest order:", dates.min())
print("Latest order:", dates.max())

print("\n========== GMV VALIDATION ==========")
print("Negative GMV:", (df["gmv"] < 0).sum())
print("Zero GMV:", (df["gmv"] == 0).sum())
print("Negative discount:", (df["discount"] < 0).sum())
print("Negative delivery fee:", (df["delivery_fee"] < 0).sum())

print("\n========== INSPECTION COMPLETE ==========")

