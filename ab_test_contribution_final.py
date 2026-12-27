
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

BASE = Path("data/processed")
LAUNCH_DATE = "2026-09-28"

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

orders["created_at_utc"] = pd.to_datetime(
    orders["created_at_utc"], utc=True
)
experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"], utc=True
)

orders["order_date_ist"] = pd.to_datetime(
    orders["order_date_ist"]
)

# All delivered night orders since launch
all_post = orders[
    orders["order_date_ist"] >= LAUNCH_DATE
].copy()

all_night = all_post[
    (all_post["status"] == "DELIVERED")
    & (all_post["order_hour_ist"].between(0, 3))
]

all_night_orders = len(all_night)

# Calculate complete calendar night-store cost
last_date = orders["order_date_ist"].max()

calendar_nights = (
    last_date - pd.Timestamp(LAUNCH_DATE)
).days + 1

night_stores = stores[
    stores["night_enabled"] == 1
]

total_store_cost = (
    len(night_stores)
    * calendar_nights
    * STORE_NIGHT_COST
)

# Join experiment assignment
data = orders.merge(
    experiment[
        ["customer_id", "experiment_group", "assigned_at"]
    ],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Only post-assignment orders since launch
data = data[
    (data["created_at_utc"] >= data["assigned_at"])
    & (data["order_date_ist"] >= LAUNCH_DATE)
].copy()

# Join rider costs
data = data.merge(
    costs,
    left_on="order_hour_ist",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

delivered = data["status"] == "DELIVERED"
revenue_eligible = data["status"].isin(
    ["DELIVERED", "REFUNDED"]
)

# Include negative-GMV refund rows in revenue
data["net_revenue"] = np.where(
    revenue_eligible,
    GROSS_MARGIN * (data["gmv"] - data["discount"])
    + data["delivery_fee"],
    0
)

data["rider_cost"] = np.where(
    delivered,
    data["rider_cost_per_order"],
    0
)

data["packaging_cost"] = np.where(
    delivered,
    PACKAGING_COST,
    0
)
data["contribution_before_store"] = (
    data["net_revenue"]
    - data["rider_cost"]
    - data["packaging_cost"]
)

data["night_orders"] = (
    delivered
    & data["order_hour_ist"].between(0, 3)
).astype(int)

# Customer-level aggregation
customer_metrics = data.groupby("customer_id").agg(
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    contribution_before_store=(
        "contribution_before_store", "sum"
    ),
    night_orders=("night_orders", "sum")
)

# Include all assigned customers, even those with zero orders
customers = (
    experiment[
        ["customer_id", "experiment_group"]
    ]
    .drop_duplicates()
    .set_index("customer_id")
    .join(customer_metrics)
    .fillna(0)
)

# Allocate all store-night costs, including zero-order nights,
# in proportion to each assigned customer's share of all
# delivered night orders since launch.
if all_night_orders == 0:
    raise ValueError("No delivered night orders found.")

customers["allocated_store_cost"] = (
    total_store_cost
    * customers["night_orders"]
    / all_night_orders
)

customers["actual_contribution"] = (
    customers["contribution_before_store"]
    - customers["allocated_store_cost"]
)

# Statistical comparison
control = customers.loc[
    customers["experiment_group"] == "control",
    "actual_contribution"
]

treatment = customers.loc[
    customers["experiment_group"] == "free_delivery",
    "actual_contribution"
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
print("\n========== FINAL A/B CONTRIBUTION TEST ==========")

print("Calendar nights:", calendar_nights)
print("Night-enabled stores:", len(night_stores))
print("Total night-store cost:", round(total_store_cost, 2))

print("All delivered night orders:", all_night_orders)
print(
    "Assigned-cohort night orders:",
    int(customers["night_orders"].sum())
)

print(
    "Night orders outside assigned cohort:",
    all_night_orders - int(customers["night_orders"].sum())
)

print("\nCONTROL")
print("Assigned users:", len(control))
print("Contribution/user:", round(control.mean(), 2))

print("\nFREE DELIVERY")
print("Assigned users:", len(treatment))
print("Contribution/user:", round(treatment.mean(), 2))

print("\nDIFFERENCE: FREE DELIVERY - CONTROL")
print("Contribution/user:", round(difference, 2))
print("95% CI:", round(lower, 2), "to", round(upper, 2))
print("P-value:", f"{test.pvalue:.8g}")

print("\n========== COMPONENTS PER CUSTOMER ==========")

print(
    customers.groupby("experiment_group")[
        [
            "net_revenue",
            "rider_cost",
            "packaging_cost",
            "contribution_before_store",
            "allocated_store_cost",
            "actual_contribution"
        ]
    ].mean().round(2).to_string()
)
print("\nFINAL CONTRIBUTION ANALYSIS COMPLETE")
