import pandas as pd
import numpy as np
from scipy import stats

orders = pd.read_csv("data/processed/orders_analysis.csv")
experiment = pd.read_csv("data/raw/extracted/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
orders["order_date_ist"] = pd.to_datetime(orders["order_date_ist"])

assignment_time = pd.Timestamp(
    "2026-09-28 05:30:00", tz="Asia/Kolkata"
)

night = orders[
    (orders["status"] == "DELIVERED") &
    (~orders["is_test"]) &
    (orders["order_hour_ist"].between(0, 3)) &
    (orders["created_at_ist"] >= assignment_time)
].copy()

night = night.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

launch = pd.Timestamp("2026-09-28")
night["week"] = (
    (night["order_date_ist"] - launch).dt.days // 7 + 1
)

weekly = (
    night.groupby(["customer_id", "experiment_group", "week"])
    .size()
    .rename("orders")
    .reset_index()
)

users = experiment[["customer_id", "experiment_group"]].drop_duplicates()
weeks = pd.DataFrame({"week": range(1, int(night["week"].max()) + 1)})

panel = users.assign(key=1).merge(
    weeks.assign(key=1), on="key"
).drop(columns="key")

panel = panel.merge(
    weekly,
    on=["customer_id", "experiment_group", "week"],
    how="left"
)

panel["orders"] = panel["orders"].fillna(0)

print("\nWEEKLY WELCH SIGNIFICANCE TEST")
print("Difference = Free Delivery minus Control")

for week in sorted(panel["week"].unique()):
    control = panel[
        (panel["week"] == week) &
        (panel["experiment_group"] == "control")
    ]["orders"].to_numpy()

    free = panel[
        (panel["week"] == week) &
        (panel["experiment_group"] == "free_delivery")
    ]["orders"].to_numpy()

    difference = free.mean() - control.mean()

    test = stats.ttest_ind(free, control, equal_var=False)

    se = np.sqrt(
        free.var(ddof=1) / len(free) +
        control.var(ddof=1) / len(control)
    )

    a = free.var(ddof=1) / len(free)
    b = control.var(ddof=1) / len(control)

    df = (a + b) ** 2 / (
        a**2 / (len(free) - 1) +
        b**2 / (len(control) - 1)
    )

    critical = stats.t.ppf(0.975, df)

    print(
        f"Week {week}: Difference={difference:.5f}, "
        f"95% CI=({difference-critical*se:.5f}, "
        f"{difference+critical*se:.5f}), "
        f"p-value={test.pvalue:.6g}"
    )