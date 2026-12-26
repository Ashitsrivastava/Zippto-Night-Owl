
import pandas as pd
import numpy as np

BASE = "data/raw/extracted/"
PROCESSED = "data/processed/"

orders = pd.read_csv(PROCESSED + "orders_analysis.csv")
assignments = pd.read_csv(BASE + "experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders = orders[
    orders["created_at_ist"] >= launch
].copy()

orders["period"] = np.where(
    orders["created_at_ist"].dt.hour.between(0, 3),
    "Night",
    "Day"
)

# ==========================================
# QUESTION 8: NIGHT REPEAT RATE
# ==========================================

night_delivered = orders[
    (orders["period"] == "Night") &
    (orders["status"] == "DELIVERED")
]

night_customer_orders = (
    night_delivered.groupby("customer_id")["order_id"]
    .nunique()
)

customers_with_night_orders = len(night_customer_orders)

repeat_customers = (
    night_customer_orders >= 2
).sum()

repeat_rate = (
    repeat_customers / customers_with_night_orders * 100
)

print("\n========== NIGHT REPEAT RATE ==========")
print("Customers with night orders:", customers_with_night_orders)
print("Repeat night customers:", repeat_customers)
print("Night repeat rate (%):", round(repeat_rate, 2))

# ==========================================
# QUESTION 9: REFUND RATE
# ==========================================

# GMV from delivered orders and absolute refunded GMV.
# Refund rows are kept separate and grouped by period.

delivered = orders[
    orders["status"] == "DELIVERED"
]

refunded = orders[
    orders["status"] == "REFUNDED"
]

delivered_gmv = (
    delivered.groupby("period")["gmv"].sum()
)

refunded_gmv = (
    refunded.groupby("period")["gmv"].sum().abs()
)

refund_summary = pd.DataFrame({
    "delivered_gmv": delivered_gmv,
    "refunded_gmv": refunded_gmv
}).fillna(0)

refund_summary["refund_rate_pct"] = (
    refund_summary["refunded_gmv"]
    / refund_summary["delivered_gmv"] * 100
)

print("\n========== REFUND RATE ==========")
print(refund_summary.round(2))



# ==========================================
# QUESTION 12: CORRECT NIGHT A/B EXPERIMENT
# ==========================================

assignments["assigned_at"] = pd.to_datetime(
    assignments["assigned_at"], utc=True
)

# Convert assignment time to IST
assignments["assigned_at_ist"] = (
    assignments["assigned_at"].dt.tz_convert("Asia/Kolkata")
)

# Use original order timestamps in UTC for comparison
orders["created_at_utc"] = (
    orders["created_at_ist"].dt.tz_convert("UTC")
)

# Attach assignment time to every customer's orders
experiment_orders = orders.merge(
    assignments[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Keep only orders placed AFTER customer assignment
experiment_orders = experiment_orders[
    experiment_orders["created_at_utc"]
    >= experiment_orders["assigned_at"]
].copy()

# Delivered Night orders only
night_orders = experiment_orders[
    (experiment_orders["period"] == "Night") &
    (experiment_orders["status"] == "DELIVERED")
]

customer_night_orders = (
    night_orders.groupby("customer_id")
    .size()
    .rename("night_orders")
    .reset_index()
)

# Retain ALL assigned customers, including zero-order customers
ab = assignments[
    ["customer_id", "experiment_group"]
].merge(
    customer_night_orders,
    on="customer_id",
    how="left"
)

ab["night_orders"] = ab["night_orders"].fillna(0)

ab_summary = ab.groupby("experiment_group").agg(
    assigned_users=("customer_id", "nunique"),
    total_night_orders=("night_orders", "sum")
)

ab_summary["night_orders_per_user"] = (
    ab_summary["total_night_orders"]
    / ab_summary["assigned_users"]
)

print("\n========== CORRECTED NIGHT A/B EXPERIMENT ==========")
print(ab_summary.round(4))

control = ab_summary.loc[
    "control", "night_orders_per_user"
]

treatment = ab_summary.loc[
    "free_delivery", "night_orders_per_user"
]

lift = ((treatment - control) / control) * 100

print("\nCorrected Night order lift (%):", round(lift, 2))

ab_summary.to_csv(
    PROCESSED + "night_ab_test_summary.csv"
)

from scipy import stats

# Customer-level observations, including zero-order customers
control_values = ab.loc[
    ab["experiment_group"] == "control",
    "night_orders"
].to_numpy()

treatment_values = ab.loc[
    ab["experiment_group"] == "free_delivery",
    "night_orders"
].to_numpy()

# Welch's independent two-sample t-test
test = stats.ttest_ind(
    treatment_values,
    control_values,
    equal_var=False
)

control_mean = control_values.mean()
treatment_mean = treatment_values.mean()

difference = treatment_mean - control_mean

# Welch confidence interval for the difference
n1 = len(treatment_values)
n0 = len(control_values)

var1 = treatment_values.var(ddof=1)
var0 = control_values.var(ddof=1)

se = np.sqrt(var1 / n1 + var0 / n0)

df = (
    (var1 / n1 + var0 / n0) ** 2
    /
    (
        (var1 / n1) ** 2 / (n1 - 1)
        +
        (var0 / n0) ** 2 / (n0 - 1)
    )
)

critical_value = stats.t.ppf(0.975, df)

lower = difference - critical_value * se
upper = difference + critical_value * se

print("\n========== NIGHT A/B SIGNIFICANCE TEST ==========")
print("Control mean:", round(control_mean, 4))
print("Free Delivery mean:", round(treatment_mean, 4))
print("Difference:", round(difference, 4))
print("95% CI:", round(lower, 4), "to", round(upper, 4))
print("P-value:", round(test.pvalue, 6))
print("Percentage lift:", round(difference / control_mean * 100, 2), "%")
