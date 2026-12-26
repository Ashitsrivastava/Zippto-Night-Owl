
import pandas as pd
from pathlib import Path

base = Path("data")
output = base / "processed"
output.mkdir(parents=True, exist_ok=True)

# Load analysis dataset
orders = pd.read_csv(output / "orders_analysis.csv")
stores = pd.read_csv(base / "raw/extracted/stores.csv")

# Convert date columns
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

orders["order_date"] = orders["created_at_ist"].dt.date
orders["order_hour"] = orders["created_at_ist"].dt.hour

# Delivery metrics only for delivered orders
delivered = orders[orders["status"] == "DELIVERED"].copy()

delivered["on_time"] = (
    delivered["delivered_minutes"]
    <= delivered["promised_minutes"]
)

delivered["delay_minutes"] = (
    delivered["delivered_minutes"]
    - delivered["promised_minutes"]
).clip(lower=0)

# ---------------------------------------
# 1. OVERALL BUSINESS SUMMARY
# ---------------------------------------

print("\n========== OVERALL BUSINESS SUMMARY ==========")

print("Total orders:", len(orders))
print("Delivered:", len(delivered))
print("Refunded:", (orders["status"] == "REFUNDED").sum())
print("Cancelled:", (orders["status"] == "CANCELLED").sum())

print("\nOrder status percentages:")
print(
    (orders["status"].value_counts(normalize=True) * 100)
    .round(2)
)

print("\nGMV by order status:")
print(
    orders.groupby("status")["gmv"]
    .agg(["count", "sum", "mean"])
    .round(2)
)

print("\nDelivered order average GMV:",
      round(delivered["gmv"].mean(), 2))

# ---------------------------------------
# 2. CITY-WISE PERFORMANCE
# ---------------------------------------

print("\n========== CITY-WISE PERFORMANCE ==========")

city_performance = orders.groupby("city").agg(
    total_orders=("order_id", "nunique"),
    delivered_orders=("status", lambda x: (x == "DELIVERED").sum()),
    refunded_orders=("status", lambda x: (x == "REFUNDED").sum()),
    cancelled_orders=("status", lambda x: (x == "CANCELLED").sum()),
    total_gmv=("gmv", "sum")
)

city_performance["delivery_rate_pct"] = (
    city_performance["delivered_orders"]
    / city_performance["total_orders"] * 100
)

city_performance["delivered_avg_gmv"] = (
    delivered.groupby("city")["gmv"].mean()
)

city_performance["delivered_gmv"] = (
    delivered.groupby("city")["gmv"].sum()
)

print(city_performance.round(2).sort_values(
    "total_orders", ascending=False
))

# ---------------------------------------
# 3. HOURLY ORDER TREND
# ---------------------------------------

print("\n========== HOURLY ORDER TREND ==========")

hourly = orders.groupby("order_hour").agg(
    total_orders=("order_id", "nunique"),
    delivered_orders=("status", lambda x: (x == "DELIVERED").sum()),
    total_gmv=("gmv", "sum")
)

hourly["delivered_avg_gmv"] = (
    delivered.groupby("order_hour")["gmv"].mean()
)

print(hourly.round(2).to_string())

# ---------------------------------------
# 4. DELIVERY PERFORMANCE
# ---------------------------------------

print("\n========== DELIVERY PERFORMANCE ==========")

print("Delivered orders:", len(delivered))

print("On-time deliveries:",
      delivered["on_time"].sum())

print("On-time delivery percentage:",
      round(delivered["on_time"].mean() * 100, 2), "%")

print("Average delivery time:",
      round(delivered["delivered_minutes"].mean(), 2), "minutes")

print("Average promised time:",
      round(delivered["promised_minutes"].mean(), 2), "minutes")

print("Average delay among late deliveries:",
      round(
          delivered.loc[~delivered["on_time"], "delay_minutes"].mean(),
          2
      ))

# ---------------------------------------
# 5. CITY-WISE DELIVERY PERFORMANCE
# ---------------------------------------

print("\n========== CITY DELIVERY PERFORMANCE ==========")

city_delivery = delivered.groupby("city").agg(
    delivered_orders=("order_id", "nunique"),
    avg_delivery_minutes=("delivered_minutes", "mean"),
    avg_promised_minutes=("promised_minutes", "mean"),
    on_time_orders=("on_time", "sum"),
    average_delay_minutes=("delay_minutes", "mean")
)

city_delivery["on_time_pct"] = (
    city_delivery["on_time_orders"]
    / city_delivery["delivered_orders"] * 100
)

print(city_delivery.round(2).sort_values(
    "on_time_pct", ascending=False
))

# ---------------------------------------
# 6. NIGHT-ENABLED STORE PERFORMANCE
# ---------------------------------------

print("\n========== NIGHT-ENABLED STORE ANALYSIS ==========")

orders_with_stores = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)

night_performance = orders_with_stores.groupby(
    "night_enabled"
).agg(
    total_orders=("order_id", "nunique"),
    delivered_orders=("status", lambda x: (x == "DELIVERED").sum()),
    refunded_orders=("status", lambda x: (x == "REFUNDED").sum()),
    cancelled_orders=("status", lambda x: (x == "CANCELLED").sum()),
    total_gmv=("gmv", "sum")
)

night_performance["delivery_rate_pct"] = (
    night_performance["delivered_orders"]
    / night_performance["total_orders"] * 100
)

print(night_performance.round(2))

# ---------------------------------------
# 7. SAVE ANALYSIS OUTPUTS
# ---------------------------------------

city_performance.to_csv(output / "eda_city_performance.csv")
hourly.to_csv(output / "eda_hourly_trends.csv")
city_delivery.to_csv(output / "eda_city_delivery.csv")
night_performance.to_csv(output / "eda_night_store_performance.csv")

print("\n========== EDA COMPLETE ==========")
print("Analysis CSV files saved in:", output)
