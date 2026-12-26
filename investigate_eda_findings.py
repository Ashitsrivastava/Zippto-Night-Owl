
import pandas as pd
from pathlib import Path

base = Path("data/processed")

orders = pd.read_csv(base / "orders_analysis.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

orders["order_hour"] = orders["created_at_ist"].dt.hour

delivered = orders[orders["status"] == "DELIVERED"].copy()

delivered["on_time"] = (
    delivered["delivered_minutes"]
    <= delivered["promised_minutes"]
)

delivered["delay_minutes"] = (
    delivered["delivered_minutes"]
    - delivered["promised_minutes"]
)

# ----------------------------------
# 1. EARLY MORNING INVESTIGATION
# ----------------------------------

print("\n========== EARLY MORNING STATUS ==========")

early = orders[orders["order_hour"].between(0, 6)]

print(
    early.groupby(["order_hour", "status"])
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum")
    )
    .round(2)
    .to_string()
)

print("\n========== 4 AM AND 5 AM DETAILS ==========")

print(
    early[early["order_hour"].isin([4, 5])]
    .groupby(["order_hour", "status", "source_system"])
    .agg(
        orders=("order_id", "count"),
        avg_gmv=("gmv", "mean"),
        total_gmv=("gmv", "sum")
    )
    .round(2)
    .to_string()
)

# ----------------------------------
# 2. DELIVERY TIME DISTRIBUTION
# ----------------------------------

print("\n========== ON-TIME VS LATE ==========")

print(delivered["on_time"].value_counts())

print("\nDelivery time statistics:")
print(
    delivered["delivered_minutes"]
    .describe(percentiles=[0.50, 0.75, 0.90, 0.95, 0.99])
    .round(2)
)

print("\nDelay among late orders:")
late = delivered[~delivered["on_time"]]

print("Late orders:", len(late))
print("Late order percentage:", round(len(late) / len(delivered) * 100, 2))
print("Average delay among late orders:",
      round(late["delay_minutes"].mean(), 2))

print("\nLate delivery percentage by promised time:")
print(
    delivered.groupby("promised_minutes")
    .agg(
        orders=("order_id", "count"),
        late_orders=("on_time", lambda x: (~x).sum())
    )
    .assign(
        late_pct=lambda x: (
            x["late_orders"] / x["orders"] * 100
        )
    )
    .round(2)
)

# ----------------------------------
# 3. STORE-LEVEL PERFORMANCE
# ----------------------------------

print("\n========== STORE LEVEL PERFORMANCE ==========")

stores = pd.read_csv("data/raw/extracted/stores.csv")

store_orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)

store_summary = store_orders.groupby(
    ["store_id", "night_enabled"]
).agg(
    total_orders=("order_id", "count"),
    delivered_orders=("status", lambda x: (x == "DELIVERED").sum()),
    refunded_orders=("status", lambda x: (x == "REFUNDED").sum()),
    cancelled_orders=("status", lambda x: (x == "CANCELLED").sum())
)

store_summary["delivery_rate_pct"] = (
    store_summary["delivered_orders"]
    / store_summary["total_orders"] * 100
)

print("\nStore summary:")
print(store_summary.round(2).to_string())

print("\n========== GROUP LEVEL STORE COMPARISON ==========")

print(
    store_summary.groupby("night_enabled")
    .agg(
        stores=("total_orders", "count"),
        avg_orders_per_store=("total_orders", "mean"),
        median_orders_per_store=("total_orders", "median"),
        avg_delivery_rate=("delivery_rate_pct", "mean")
    )
    .round(2)
)

print("\nINVESTIGATION COMPLETE")
