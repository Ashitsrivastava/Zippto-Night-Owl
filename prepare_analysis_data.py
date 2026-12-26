
import pandas as pd
from pathlib import Path

base = Path("data")

# Load deduplicated orders
orders = pd.read_csv(base / "processed/orders_clean.csv")

# Normalize timestamps
app_mask = orders["source_system"].eq("app")
legacy_mask = orders["source_system"].eq("legacy_pos")

normalized = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, UTC]"
)

app_time = pd.to_datetime(
    orders.loc[app_mask, "created_at"],
    format="mixed",
    errors="coerce"
)

app_time = (
    app_time.dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

legacy_time = pd.to_datetime(
    orders.loc[legacy_mask, "created_at"],
    format="mixed",
    errors="coerce",
    utc=True
)

normalized.loc[app_mask] = app_time
normalized.loc[legacy_mask] = legacy_time

if normalized.isna().any():
    raise ValueError("Invalid timestamps found. Stopping analysis preparation.")

orders["created_at_utc"] = normalized
orders["created_at_ist"] = normalized.dt.tz_convert("Asia/Kolkata")

# Create useful time dimensions
orders["order_date_ist"] = orders["created_at_ist"].dt.date
orders["order_hour_ist"] = orders["created_at_ist"].dt.hour
orders["order_day_ist"] = orders["created_at_ist"].dt.day_name()

# Audit test orders before excluding them
print("========== TEST ORDER AUDIT ==========")
print("Total orders:", len(orders))
print("Test orders:", orders["is_test"].sum())
print("Non-test orders:", (~orders["is_test"]).sum())

print("\nTest orders by status:")
print(
    orders.loc[orders["is_test"], "status"]
    .value_counts()
)

# Create business-analysis dataset
analysis = orders.loc[~orders["is_test"]].copy()

# Validate
customers = pd.read_csv(base / "raw/extracted/customers.csv")

unmatched = ~analysis["customer_id"].isin(customers["customer_id"])

print("\n========== FINAL ANALYSIS DATA ==========")
print("Analysis rows:", len(analysis))
print("Unique order IDs:", analysis["order_id"].nunique())
print("Remaining test orders:", analysis["is_test"].sum())
print("Unmatched customers:", unmatched.sum())
print("Invalid timestamps:", analysis["created_at_utc"].isna().sum())

print("\nStatus distribution:")
print(analysis["status"].value_counts())

print("\nCity distribution:")
print(analysis["city"].value_counts())

print("\nOrder hour range:")
print(
    analysis["order_hour_ist"].min(),
    "to",
    analysis["order_hour_ist"].max()
)

# Save without modifying cleaned source
output = base / "processed/orders_analysis.csv"
analysis.to_csv(output, index=False)

print("\nSaved:", output)
print("ANALYSIS DATA PREPARATION COMPLETE")
