
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

BASE = Path("data/processed")
LAUNCH_DATE = pd.Timestamp("2026-09-28")

GROSS_MARGIN = 0.22
PACKAGING_COST = 7.0
STORE_NIGHT_COST = 2300.0

# Load data
orders = pd.read_csv(BASE / "orders_analysis.csv")
experiment = pd.read_csv(
    "data/raw/extracted/experiment_assignment.csv"
)
costs = pd.read_csv(
    "data/raw/extracted/cost_rider_by_hour.csv"
)
stores = pd.read_csv(
    "data/raw/extracted/stores.csv"
)

# Parse timestamps
orders["created_at_utc"] = pd.to_datetime(
    orders["created_at_utc"], utc=True
)
orders["order_date_ist"] = pd.to_datetime(
    orders["order_date_ist"]
)
experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"], utc=True
)

# All delivered Night orders since launch
all_night = orders[
    (orders["status"] == "DELIVERED")
    & (orders["order_date_ist"] >= LAUNCH_DATE)
    & (orders["order_hour_ist"].between(0, 3))
].copy()

all_night_orders = len(all_night)

# Store fixed cost
night_stores = stores[stores["night_enabled"] == 1]

last_date = orders["order_date_ist"].max()
calendar_nights = (
    last_date - LAUNCH_DATE
).days + 1

total_store_cost = (
    len(night_stores)
    * calendar_nights
    * STORE_NIGHT_COST
)

# Experiment assignment
assignment = experiment[
    ["customer_id", "experiment_group", "assigned_at"]
].drop_duplicates("customer_id")

# Only Night delivered orders after assignment
night = all_night.merge(
    assignment,
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

night = night[
    night["created_at_utc"] >= night["assigned_at"]
].copy()

# Join rider costs
night = night.merge(
    costs,
    left_on="order_hour_ist",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

if night["rider_cost_per_order"].isna().any():
    raise ValueError("Missing rider cost for some Night orders.")

# Delivered Night revenue and costs
night["net_revenue"] = (
    GROSS_MARGIN * (night["gmv"] - night["discount"])
    + night["delivery_fee"]
)

night["rider_cost"] = night["rider_cost_per_order"]
night["packaging_cost"] = PACKAGING_COST
night["night_orders"] = 1

# Refunds: match to original delivered order
refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(
        r"-R$", "", regex=True
    )
)

originals = orders[
    orders["status"] == "DELIVERED"
][
    [
        "order_id",
        "created_at_utc",
        "order_date_ist",
        "order_hour_ist"
    ]
].rename(
    columns={
        "created_at_utc": "original_created_at_utc",
        "order_date_ist": "original_order_date_ist",
        "order_hour_ist": "original_order_hour_ist"
    }
)

refunds = refunds.merge(
    originals,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    validate="many_to_one"
)

if refunds["original_created_at_utc"].isna().any():
    raise ValueError("Some refunds have no original delivered order.")

# Attach experiment group to refund's customer
refunds = refunds.merge(
    assignment,
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Classify refund using ORIGINAL order date and hour
night_refunds = refunds[
    (refunds["original_order_date_ist"] >= LAUNCH_DATE)
    & (refunds["original_order_hour_ist"].between(0, 3))
    & (
        refunds["original_created_at_utc"]
        >= refunds["assigned_at"]
    )
].copy()

night_refunds["refund_revenue"] = (
    GROSS_MARGIN
    * (night_refunds["gmv"] - night_refunds["discount"])
    + night_refunds["delivery_fee"]
)

# Aggregate delivered orders by customer
delivered_metrics = night.groupby("customer_id").agg(
    night_net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    night_orders=("night_orders", "sum")
)

# Aggregate refunds by customer
refund_metrics = night_refunds.groupby("customer_id").agg(
    refund_revenue=("refund_revenue", "sum")
)

# Include all assigned customers, including zero-order users
customers = (
    assignment[
        ["customer_id", "experiment_group"]
    ]
    .set_index("customer_id")
    .join(delivered_metrics)
    .join(refund_metrics)
    .fillna(0)
)

# Contribution before fixed store cost
customers["contribution_before_store"] = (
    customers["night_net_revenue"]
    + customers["refund_revenue"]
    - customers["rider_cost"]
    - customers["packaging_cost"]
)

# Allocate fixed cost using ALL Night delivered orders,
# including 581 orders placed before experiment assignment.
customers["allocated_store_cost"] = (
    total_store_cost
    * customers["night_orders"]
    / all_night_orders
)

customers["night_contribution"] = (
    customers["contribution_before_store"]
    - customers["allocated_store_cost"]
)

# Statistical test: customer-level contribution
control = customers.loc[
    customers["experiment_group"] == "control",
    "night_contribution"
]

treatment = customers.loc[
    customers["experiment_group"] == "free_delivery",
    "night_contribution"
]

test = stats.ttest_ind(
    treatment, control, equal_var=False
)

difference = treatment.mean() - control.mean()

se = np.sqrt(
    treatment.var(ddof=1) / len(treatment)
    + control.var(ddof=1) / len(control)
)

critical = stats.t.ppf(0.975, test.df)

lower = difference - critical * se
upper = difference + critical * se

# Results
print("\n========== NIGHT-ONLY A/B CONTRIBUTION ==========")

print("Calendar nights:", calendar_nights)
print("Night-enabled stores:", len(night_stores))
print("Total fixed store cost:", round(total_store_cost, 2))

print("All Night delivered orders:", all_night_orders)
print("Post-assignment Night orders:", int(customers["night_orders"].sum()))
print("Pre-assignment Night orders:", all_night_orders - int(customers["night_orders"].sum()))

print("Matched Night refunds:", len(night_refunds))

print("\nCONTROL")
print("Assigned users:", len(control))
print("Night contribution/user:", round(control.mean(), 2))

print("\nFREE DELIVERY")
print("Assigned users:", len(treatment))
print("Night contribution/user:", round(treatment.mean(), 2))

print("\nFREE DELIVERY - CONTROL")
print("Difference/user:", round(difference, 2))
print("95% CI:", round(lower, 2), "to", round(upper, 2))
print("P-value:", f"{test.pvalue:.8g}")

print("\n========== COMPONENTS PER CUSTOMER ==========")
print(
    customers.groupby("experiment_group")[
        [
            "night_net_revenue",
            "refund_revenue",
            "rider_cost",
            "packaging_cost",
            "allocated_store_cost",
            "night_contribution"
        ]
    ].mean().round(2).to_string()
)

print("\nNIGHT-ONLY A/B ANALYSIS COMPLETE")
