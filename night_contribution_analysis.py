
import pandas as pd
import numpy as np

# ==========================================
# 1. LOAD DATA
# ==========================================

BASE = "data/raw/extracted/"
PROCESSED = "data/processed/"

orders = pd.read_csv(PROCESSED + "orders_analysis.csv")
stores = pd.read_csv(BASE + "stores.csv")
rider_costs = pd.read_csv(BASE + "cost_rider_by_hour.csv")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
orders["order_date_ist"] = pd.to_datetime(orders["order_date_ist"])

# ==========================================
# 2. FILTER: SINCE LAUNCH
# ==========================================

launch_date = pd.Timestamp("2026-09-28")

orders = orders[
    orders["order_date_ist"] >= launch_date
].copy()

# Delivered orders only, as required by questions.md
delivered = orders[
    orders["status"] == "DELIVERED"
].copy()

# Night = 00:00 to before 04:00 IST
delivered["period"] = np.where(
    delivered["order_hour_ist"].between(0, 3),
    "Night",
    "Day"
)

# ==========================================
# 3. FINANCIAL CALCULATIONS
# ==========================================

delivered = delivered.merge(
    rider_costs,
    left_on="order_hour_ist",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

delivered = delivered.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)

assert delivered["rider_cost_per_order"].notna().all()
assert delivered["night_enabled"].notna().all()

# Official cost-sheet formula
delivered["net_revenue"] = (
    0.22 * (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

delivered["packaging_cost"] = 7.0

# ==========================================
# 4. NIGHT STORE COST ALLOCATION
# ==========================================

# Each enabled store incurs ₹2,300 for every night
# since launch, including nights with zero orders.

night_enabled_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )
]["store_id"].unique()

all_nights = pd.date_range(
    start=launch_date,
    end=orders["order_date_ist"].max(),
    freq="D"
)

store_nights = pd.MultiIndex.from_product(
    [night_enabled_stores, all_nights],
    names=["store_id", "order_date_ist"]
).to_frame(index=False)

night_orders = delivered[
    delivered["period"] == "Night"
].copy()

night_store_counts = (
    night_orders.groupby(["store_id", "order_date_ist"])
    .size()
    .reset_index(name="night_order_count")
)

store_nights = store_nights.merge(
    night_store_counts,
    on=["store_id", "order_date_ist"],
    how="left"
)

store_nights["night_order_count"] = (
    store_nights["night_order_count"].fillna(0)
)

store_nights["store_night_cost"] = 2300.0

store_nights["allocated_store_cost"] = np.where(
    store_nights["night_order_count"] > 0,
    2300.0 / store_nights["night_order_count"],
    0.0
)

night_allocations = store_nights[
    ["store_id", "order_date_ist", "allocated_store_cost"]
]

delivered = delivered.merge(
    night_allocations,
    on=["store_id", "order_date_ist"],
    how="left"
)

delivered["allocated_store_cost"] = (
    delivered["allocated_store_cost"].fillna(0)
)

# ==========================================
# 5. CONTRIBUTION MARGIN
# ==========================================

# 5. CORRECT STORE COST ALLOCATION
# ==========================================

# Day orders must never receive night-store costs.
delivered["allocated_store_cost"] = np.where(
    delivered["period"] == "Night",
    delivered["allocated_store_cost"],
    0.0
)

# Zero-order store-nights still incur the full fixed cost.
zero_store_nights = store_nights[
    store_nights["night_order_count"] == 0
].copy()

zero_order_store_cost = zero_store_nights[
    "store_night_cost"
].sum()

# ==========================================
# 6. CONTRIBUTION MARGIN
# ==========================================

delivered["contribution"] = (
    delivered["net_revenue"]
    - delivered["rider_cost_per_order"]
    - delivered["packaging_cost"]
    - delivered["allocated_store_cost"]
)

# ==========================================
# 7. NIGHT VS DAY SUMMARY
# ==========================================

summary = delivered.groupby("period").agg(
    delivered_orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost_per_order", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    store_cost=("allocated_store_cost", "sum"),
    total_contribution=("contribution", "sum")
)

# Include costs of enabled store-nights with zero orders.
summary.loc["Night", "store_cost"] += zero_order_store_cost
summary.loc["Night", "total_contribution"] -= zero_order_store_cost

summary["contribution_per_order"] = (
    summary["total_contribution"]
    / summary["delivered_orders"]
)

print("\n========== NIGHT VS DAY CONTRIBUTION ==========")
print(summary.round(2))

print("\n========== ZERO-ORDER STORE-NIGHT AUDIT ==========")
print("Total enabled store-nights:", len(store_nights))
print("Zero-order store-nights:", len(zero_store_nights))
print("Zero-order store-night costs:", zero_order_store_cost)

# ==========================================
# 8. CITY-WISE NIGHT CONTRIBUTION
# ==========================================

city_night = (
    delivered[delivered["period"] == "Night"]
    .groupby("city")
    .agg(
        night_orders=("order_id", "count"),
        total_contribution=("contribution", "sum")
    )
)

# Attribute zero-order store-night costs to their respective cities.
zero_cost_by_city = (
    zero_store_nights
    .merge(
        stores[["store_id", "city"]],
        on="store_id",
        how="left",
        validate="many_to_one"
    )
    .groupby("city")["store_night_cost"]
    .sum()
)

city_night["zero_order_store_cost"] = (
    zero_cost_by_city.reindex(city_night.index).fillna(0)
)

city_night["total_contribution"] -= (
    city_night["zero_order_store_cost"]
)

city_night["contribution_per_night_order"] = (
    city_night["total_contribution"]
    / city_night["night_orders"]
)

city_night = city_night.sort_values(
    "contribution_per_night_order"
)

print("\n========== CITY NIGHT CONTRIBUTION ==========")
print(city_night.round(2))

# ==========================================
# 9. SAVE RESULTS
# ==========================================

delivered.to_csv(
    PROCESSED + "orders_contribution.csv",
    index=False
)

summary.to_csv(
    PROCESSED + "night_day_contribution.csv"
)

city_night.to_csv(
    PROCESSED + "city_night_contribution.csv"
)

store_nights.to_csv(
    PROCESSED + "night_store_cost_allocation.csv",
    index=False
)

print("\nSaved all contribution analysis files.")
print("CONTRIBUTION ANALYSIS COMPLETE")
