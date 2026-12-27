import sqlite3
import pandas as pd

DB = "data/zippto.db"
LAUNCH_DATE = "2026-09-28"
STORE_NIGHT_COST = 2300
PACKAGING_COST = 7
GROSS_MARGIN = 0.22

conn = sqlite3.connect(DB)

orders = pd.read_sql_query("SELECT * FROM orders", conn)
stores = pd.read_sql_query("SELECT * FROM stores", conn)
rider = pd.read_sql_query("SELECT * FROM cost_rider_by_hour", conn)

conn.close()

# Exclude test orders
orders = orders[orders["is_test"] == 0].copy()

delivered = orders[orders["status"] == "DELIVERED"].copy()
refunds = orders[
    (orders["status"] == "REFUNDED")
    & orders["order_id"].str.endswith("-R")
].copy()

# Match refunds to original delivered orders
refunds["original_order_id"] = refunds["order_id"].str[:-2]

originals = delivered[
    ["order_id", "city", "store_id", "order_date_ist", "order_hour_ist"]
].rename(columns={
    "order_id": "matched_order_id",
    "city": "original_city",
    "store_id": "original_store_id",
    "order_date_ist": "original_order_date_ist",
    "order_hour_ist": "original_order_hour_ist"
})

refunds = refunds.merge(
    originals,
    left_on="original_order_id",
    right_on="matched_order_id",
    how="left"
)

print("\n========== REFUND VALIDATION ==========")
print("Refund rows:", len(refunds))
print("Matched refunds:", refunds["original_city"].notna().sum())
print("Unmatched refunds:", refunds["original_city"].isna().sum())
# Q2: City-wise net GMV
# Delivered orders since launch
launch_delivered = delivered[
    delivered["order_date_ist"] >= LAUNCH_DATE
].copy()	
launch_refunds = refunds[
    refunds["original_order_date_ist"] >= LAUNCH_DATE
].copy()

city_gmv = launch_delivered.groupby("city")["gmv"].sum()
city_refund = launch_refunds.groupby("original_city")["gmv"].sum()

q2 = pd.DataFrame({
    "delivered_gmv": city_gmv,
    "refund_gmv": city_refund
}).fillna(0)

q2["net_gmv"] = q2["delivered_gmv"] + q2["refund_gmv"]
q2 = q2.sort_values("net_gmv", ascending=False)

print("\n========== Q2: CITY NET GMV ==========")
print(q2.round(2))

# Delivered orders since launch
base = launch_delivered.copy()

base["period"] = base["order_hour_ist"].apply(
    lambda h: "Night" if 0 <= h <= 3 else "Day"
)

# Q3: Night share among delivered orders
night_count = (base["period"] == "Night").sum()
total_count = len(base)

print("\n========== Q3: NIGHT ORDER SHARE ==========")
print("Total delivered orders:", total_count)
print("Night delivered orders:", night_count)
print("Night share (%):", round(100 * night_count / total_count, 2))

# Q6: Contribution calculation
base = base.merge(rider, left_on="order_hour_ist", right_on="hour")

base["net_revenue"] = (
    GROSS_MARGIN * (base["gmv"] - base["discount"])
    + base["delivery_fee"]
)

base["rider_cost"] = base["rider_cost_per_order"]
base["packaging_cost"] = PACKAGING_COST

base["contribution_before_store"] = (
    base["net_revenue"]
    - base["rider_cost"]
    - base["packaging_cost"]
)

# Count all calendar nights from launch through last data date
last_date = orders["order_date_ist"].max()

night_count_days = (
    pd.to_datetime(last_date) - pd.to_datetime(LAUNCH_DATE)
).days + 1
night_count_days = (
    pd.to_datetime(last_date) - pd.to_datetime(LAUNCH_DATE)
).days + 1

night_stores = stores[stores["night_enabled"] == 1].copy()

total_store_night_cost = (
    len(night_stores) * night_count_days * STORE_NIGHT_COST
)

night_store_cost_by_city = (
    night_stores.groupby("city").size()
    * night_count_days
    * STORE_NIGHT_COST
)

# Q6: Day vs Night contribution
q6 = base.groupby("period").agg(
    delivered_orders=("order_id", "count"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    contribution_before_store=("contribution_before_store", "sum")
)

q6["store_cost"] = 0.0
q6.loc["Night", "store_cost"] = total_store_night_cost

q6["total_contribution"] = (
    q6["contribution_before_store"] - q6["store_cost"]
)

q6["contribution_per_order"] = (
    q6["total_contribution"] / q6["delivered_orders"]
)

print("\n========== Q6: DAY VS NIGHT PROFITABILITY ==========")
print("Calendar nights:", night_count_days)
print("Night-enabled stores:", len(night_stores))
print("Total store-night cost:", total_store_night_cost)
print(q6.round(2))

# Q7: City-wise Night contribution
night = base[base["period"] == "Night"].copy()

q7 = night.groupby("city").agg(
    night_orders=("order_id", "count"),
    contribution_before_store=("contribution_before_store", "sum")
)

q7["store_cost"] = night_store_cost_by_city
q7["store_cost"] = q7["store_cost"].fillna(0)

q7["total_contribution"] = (
    q7["contribution_before_store"] - q7["store_cost"]
)
	
q7["contribution_per_order"] = (
    q7["total_contribution"] / q7["night_orders"]
)

q7 = q7.sort_values("contribution_per_order")

print("\n========== Q7: CITY NIGHT PROFITABILITY ==========")
print(q7.round(2))

# Q9: Refund rate by ORIGINAL order's Night/Day period
refund_base = refunds[
    refunds["original_order_date_ist"] >= LAUNCH_DATE
].copy()

refund_base["period"] = refund_base["original_order_hour_ist"].apply(
    lambda h: "Night" if 0 <= h <= 3 else "Day"
)
refund_gmv = (
    refund_base.groupby("period")["gmv"].sum().abs()
)

delivered_gmv = base.groupby("period")["gmv"].sum()

q9 = pd.DataFrame({
    "delivered_gmv": delivered_gmv,
    "refunded_gmv": refund_gmv
}).fillna(0)

q9["refund_rate_pct"] = (
    100 * q9["refunded_gmv"] / q9["delivered_gmv"]
)

print("\n========== Q9: CORRECTED REFUND RATE ==========")
print(q9.round(2))

print("\n========== FINAL METRICS COMPLETE ==========")