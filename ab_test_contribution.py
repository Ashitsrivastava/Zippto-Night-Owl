
import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

BASE = Path("data/processed")

orders = pd.read_csv(BASE / "orders_analysis.csv")
experiment = pd.read_csv(
    "data/raw/extracted/experiment_assignment.csv"
)
costs = pd.read_csv(
    "data/raw/extracted/cost_rider_by_hour.csv"
)

orders["created_at_utc"] = pd.to_datetime(
    orders["created_at_utc"], utc=True
)
experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"], utc=True
)

data = orders.merge(
    experiment[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Only orders after experiment assignment
data = data[
    data["created_at_utc"] >= data["assigned_at"]
].copy()

data = data.merge(
    costs,
    left_on="order_hour_ist",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

delivered = data["status"] == "DELIVERED"

data["delivered_gmv"] = data["gmv"].where(delivered, 0)
data["delivery_fees"] = data["delivery_fee"].where(delivered, 0)
data["discounts"] = data["discount"].where(delivered, 0)
data["rider_cost"] = data["rider_cost_per_order"].where(
    delivered, 0
)

# Aggregate to customer level
customer_metrics = data.groupby("customer_id").agg(
    delivered_gmv=("delivered_gmv", "sum"),
    delivery_fees=("delivery_fees", "sum"),
    discounts=("discounts", "sum"),
    rider_cost=("rider_cost", "sum")
)

# Include customers with zero post-experiment orders
customers = experiment[
    ["customer_id", "experiment_group"]
].drop_duplicates().set_index("customer_id")

customers = customers.join(customer_metrics).fillna(0)

customers["contribution_proxy"] = (
    customers["delivered_gmv"]
    + customers["delivery_fees"]
    - customers["discounts"]
    - customers["rider_cost"]
)

control = customers.loc[
    customers["experiment_group"] == "control",
    "contribution_proxy"
]

treatment = customers.loc[
    customers["experiment_group"] == "free_delivery",
    "contribution_proxy"
]

test = stats.ttest_ind(
    treatment, control, equal_var=False
)

difference = treatment.mean() - control.mean()

se = np.sqrt(
    treatment.var(ddof=1) / len(treatment)
    + control.var(ddof=1) / len(control)
)

df = test.df
critical = stats.t.ppf(0.975, df)

lower = difference - critical * se
upper = difference + critical * se

print("\n========== CONTRIBUTION PROXY TEST ==========")

print("Control average:", round(control.mean(), 2))
print("Free Delivery average:", round(treatment.mean(), 2))
print("Difference:", round(difference, 2))
print("95% confidence interval:", round(lower, 2), "to", round(upper, 2))
print("P-value:", round(test.pvalue, 6))

if test.pvalue < 0.05:
    print("Result: Statistically significant difference")
else:
    print("Result: No statistically significant difference")

print("\n========== COMPONENTS PER CUSTOMER ==========")

print(
    customers.groupby("experiment_group")[
        [
            "delivered_gmv",
            "delivery_fees",
            "discounts",
            "rider_cost",
            "contribution_proxy"
        ]
    ].mean().round(2).to_string()
)

customers.reset_index().to_csv(
    BASE / "ab_test_contribution_customers.csv",
    index=False
)

print("\nSaved: data/processed/ab_test_contribution_customers.csv")
print("\nCONTRIBUTION ANALYSIS COMPLETE")
