
import pandas as pd
from pathlib import Path

BASE = Path("data/processed")

print("Loading datasets...")

orders = pd.read_csv(BASE / "orders_analysis.csv")
experiment = pd.read_csv(
    "data/raw/extracted/experiment_assignment.csv"
)
rider_cost = pd.read_csv(
    "data/raw/extracted/cost_rider_by_hour.csv"
)

experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"], utc=True
)
orders["created_at_utc"] = pd.to_datetime(
    orders["created_at_utc"], utc=True
)

# Join experiment assignment
data = orders.merge(
    experiment[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Keep only post-experiment orders
data = data[
    data["created_at_utc"] >= data["assigned_at"]
].copy()

# Attach rider cost by local order hour
data = data.merge(
    rider_cost,
    left_on="order_hour_ist",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

# Calculate delivered-order rider cost.
# Assumption: rider cost applies to each delivered order.
data["rider_cost"] = data["rider_cost_per_order"].where(
    data["status"] == "DELIVERED", 0
)

data["delivered_gmv"] = data["gmv"].where(
    data["status"] == "DELIVERED", 0
)

data["delivered_discount"] = data["discount"].where(
    data["status"] == "DELIVERED", 0
)

data["delivery_fee"] = data["delivery_fee"].where(
    data["status"] == "DELIVERED", 0
)

print("\nMissing rider cost:", data["rider_cost_per_order"].isna().sum())

# Customer-level metrics: retain zero-order customers
customer_base = experiment[
    ["customer_id", "experiment_group"]
].drop_duplicates().set_index("customer_id")

metrics = data.groupby("customer_id").agg(
    orders=("order_id", "count"),
    delivered_orders=("status", lambda x: (x == "DELIVERED").sum()),
    delivered_gmv=("delivered_gmv", "sum"),
    discounts=("delivered_discount", "sum"),
    delivery_fees=("delivery_fee", "sum"),
    rider_cost=("rider_cost", "sum")
)

customer_base = customer_base.join(metrics).fillna(0)

summary = customer_base.groupby("experiment_group").agg(
    customers=("experiment_group", "size"),
    avg_delivered_orders=("delivered_orders", "mean"),
    avg_delivered_gmv=("delivered_gmv", "mean"),
    avg_discounts=("discounts", "mean"),
    avg_delivery_fees=("delivery_fees", "mean"),
    avg_rider_cost=("rider_cost", "mean")
)

print("\n========== UNIT ECONOMICS PER ASSIGNED CUSTOMER ==========")
print(summary.round(2).to_string())

print("\n========== PER DELIVERED ORDER ==========")

for group, group_data in data.groupby("experiment_group"):
    delivered = group_data[group_data["status"] == "DELIVERED"]

    print(f"\n{group}")
    print("Delivered orders:", len(delivered))

    if len(delivered):
        print("Average GMV:", round(delivered["gmv"].mean(), 2))
        print("Average discount:", round(delivered["discount"].mean(), 2))
        print("Average delivery fee:", round(delivered["delivery_fee"].mean(), 2))
        print(
            "Average rider cost:",
            round(delivered["rider_cost_per_order"].mean(), 2)
        )

print("\nECONOMICS ANALYSIS COMPLETE")
