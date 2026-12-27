import pandas as pd
import numpy as np
from pathlib import Path

LAUNCH = pd.Timestamp("2026-09-28")
ASSIGNMENT_TIME = pd.Timestamp("2026-09-28 05:30:00", tz="Asia/Kolkata")

orders = pd.read_csv("data/processed/orders_analysis.csv")
experiment = pd.read_csv("data/raw/extracted/experiment_assignment.csv")

# Parse timestamps
orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
orders["order_date_ist"] = pd.to_datetime(orders["order_date_ist"])

# Keep only delivered Night orders after experiment assignment
night = orders[
    (orders["status"] == "DELIVERED") &
    (orders["is_test"] == False) &
    (orders["order_hour_ist"].between(0, 3)) &
    (orders["created_at_ist"] >= ASSIGNMENT_TIME)
].copy()

# Attach experiment group
night = night.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Assign 7-day periods from launch
night["week_number"] = (
    (night["order_date_ist"] - LAUNCH).dt.days // 7 + 1
)

night = night[night["week_number"] >= 1]

# Count each customer's orders in each week
customer_week = (
    night.groupby(["customer_id", "experiment_group", "week_number"])
    .agg(
        night_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        net_gmv=("gmv", lambda x: 0)
    )
    .reset_index()
)

# Calculate net GMV after discounts separately
net = (
    night.assign(net_gmv=night["gmv"] - night["discount"])
    .groupby(["customer_id", "week_number"])["net_gmv"]
    .sum()
    .reset_index()
)

customer_week = customer_week.drop(columns=["net_gmv"])
customer_week = customer_week.merge(
    net, on=["customer_id", "week_number"], how="left"
)

# Include zero-order assigned customers in every week
groups = experiment[["customer_id", "experiment_group"]].drop_duplicates()
max_week = int(night["week_number"].max())

weeks = pd.DataFrame({"week_number": range(1, max_week + 1)})

panel = groups.assign(key=1).merge(
    weeks.assign(key=1), on="key"
).drop(columns="key")

panel = panel.merge(
    customer_week,
    on=["customer_id", "experiment_group", "week_number"],
    how="left"
)

panel[["night_orders", "gross_gmv", "net_gmv"]] = (
    panel[["night_orders", "gross_gmv", "net_gmv"]].fillna(0)
)

# Weekly summary
summary = (
    panel.groupby(["week_number", "experiment_group"])
    .agg(
        assigned_users=("customer_id", "nunique"),
        active_users=("night_orders", lambda x: (x > 0).sum()),
        total_night_orders=("night_orders", "sum"),
        total_gross_gmv=("gross_gmv", "sum"),
        total_net_gmv=("net_gmv", "sum"),
        orders_per_user=("night_orders", "mean")
    )
    .reset_index()
)

summary["active_rate_pct"] = (
    summary["active_users"] / summary["assigned_users"] * 100
)

summary["gross_aov"] = np.where(
    summary["total_night_orders"] > 0,
    summary["total_gross_gmv"] / summary["total_night_orders"],
    0
)

summary["net_aov"] = np.where(
    summary["total_night_orders"] > 0,
    summary["total_net_gmv"] / summary["total_night_orders"],
    0
)

# Compare Free Delivery with Control
wide = summary.pivot(
    index="week_number",
    columns="experiment_group",
    values=["orders_per_user", "active_rate_pct", "gross_aov", "net_aov"]
)

print("\n========== WEEKLY EXPERIMENT RESULTS ==========")

for week in wide.index:
    control = wide.loc[week, ("orders_per_user", "control")]
    free = wide.loc[week, ("orders_per_user", "free_delivery")]

    lift = ((free / control) - 1) * 100 if control else 0

    print(f"\nWEEK {week}")
    print(f"Control orders/user: {control:.4f}")
    print(f"Free Delivery orders/user: {free:.4f}")
    print(f"Order frequency lift: {lift:.2f}%")
    print(
        "Control active rate: "
        f"{wide.loc[week, ('active_rate_pct', 'control')]:.2f}%"
    )
    print(
        "Free Delivery active rate: "
        f"{wide.loc[week, ('active_rate_pct', 'free_delivery')]:.2f}%"
    )
    print(
        "Control gross AOV: "
        f"₹{wide.loc[week, ('gross_aov', 'control')]:.2f}"
    )
    print(
        "Free Delivery gross AOV: "
        f"₹{wide.loc[week, ('gross_aov', 'free_delivery')]:.2f}"
    )

# Save detailed output
Path("reports").mkdir(exist_ok=True)
summary.to_csv("reports/weekly_night_experiment.csv", index=False)

print("\nSaved: reports/weekly_night_experiment.csv")
print("Experiment users:", len(groups))
print("Weeks analysed:", max_week)
