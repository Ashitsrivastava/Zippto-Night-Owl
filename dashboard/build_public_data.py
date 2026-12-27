import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
SOURCE_DB = BASE_DIR / "data" / "zippto.db"
PUBLIC_DB = BASE_DIR / "dashboard" / "public_data.db"


def main():
    if not SOURCE_DB.exists():
        raise FileNotFoundError(f"Original database not found: {SOURCE_DB}")

    # Open original database in READ-ONLY mode.
    source_uri = SOURCE_DB.resolve().as_uri() + "?mode=ro"

    with sqlite3.connect(source_uri, uri=True) as conn:
        orders = pd.read_sql_query("SELECT * FROM orders", conn)
        assignment = pd.read_sql_query(
            "SELECT * FROM experiment_assignment", conn
        )

    print("Original orders loaded:", len(orders))
    print("Experiment assignments loaded:", len(assignment))

    # ---------------- ORDER AGGREGATION ----------------

    orders["order_date_ist"] = pd.to_datetime(
    orders["order_date_ist"], errors="coerce"
).dt.strftime("%Y-%m-%d")

    orders["order_hour_ist"] = pd.to_numeric(
        orders["order_hour_ist"], errors="coerce"
    )

    orders["gmv"] = pd.to_numeric(orders["gmv"], errors="coerce")
    orders["delivered_minutes"] = pd.to_numeric(
        orders["delivered_minutes"], errors="coerce"
    )
    orders["promised_minutes"] = pd.to_numeric(
        orders["promised_minutes"], errors="coerce"
    )

    orders["is_delivered"] = orders["status"].eq("DELIVERED")

    valid_delivery = (
        orders["is_delivered"]
        & orders["delivered_minutes"].notna()
        & orders["promised_minutes"].notna()
    )

    orders["delay_minutes"] = (
        orders["delivered_minutes"] - orders["promised_minutes"]
    ).clip(lower=0)

    orders["valid_delivery"] = valid_delivery
    orders["on_time"] = (
        valid_delivery & (orders["delay_minutes"] == 0)
    )
    orders["late"] = (
        valid_delivery & (orders["delay_minutes"] > 0)
    )

    orders["delivered_gmv"] = orders["gmv"].where(
        orders["is_delivered"], 0
    )

    orders["delivery_minutes_sum"] = orders[
        "delivered_minutes"
    ].where(valid_delivery, 0)

    orders["late_delay_sum"] = orders[
        "delay_minutes"
    ].where(orders["late"], 0)
    # ---------------- EXPERIMENT GROUP MERGE ----------------

    orders_for_agg = orders.merge(
        assignment[["customer_id", "experiment_group"]],
        on="customer_id",
        how="left"
    )

    orders_for_agg["experiment_group"] = (
        orders_for_agg["experiment_group"].fillna("Unassigned")
    )

    orders_agg = (
        orders_for_agg.groupby(
    [
        "city",
        "order_date_ist",
        "order_hour_ist",
        "status",
        "experiment_group"
    ],
            dropna=False
        )
        .agg(
            total_orders=("order_id", "count"),
            delivered_orders=("is_delivered", "sum"),
            delivered_gmv=("delivered_gmv", "sum"),
            valid_delivery_count=("valid_delivery", "sum"),
            delivery_minutes_sum=("delivery_minutes_sum", "sum"),
            on_time_orders=("on_time", "sum"),
            late_orders=("late", "sum"),
            late_delay_sum=("late_delay_sum", "sum"),
        )
        .reset_index()
    )

    orders_agg["period"] = orders_agg["order_hour_ist"].apply(
        lambda hour: (
            "Night" if pd.notna(hour) and 0 <= hour <= 3 else "Day"
        )
    )
    # ---------------- WEEK CALCULATION ----------------

    orders_agg["order_date_ist"] = pd.to_datetime(
        orders_agg["order_date_ist"],
        errors="coerce"
    )

    launch_date = pd.Timestamp("2026-09-28")

    days_since_launch = (
        orders_agg["order_date_ist"] - launch_date
    ).dt.days

    orders_agg["week_number"] = days_since_launch.apply(
        lambda days: (
            "Pre-launch"
            if pd.isna(days) or days < 0
            else f"Week {int(days // 7) + 1}"
        )
    )

    # ---------------- A/B TEST AGGREGATION ----------------



    orders["created_at_utc"] = pd.to_datetime(
        orders["created_at_utc"], utc=True, errors="coerce"
    )

    assignment["assigned_at"] = pd.to_datetime(
        assignment["assigned_at"], utc=True, errors="coerce"
    )

    experiment = orders[
        (orders["status"] == "DELIVERED")
        & (orders["order_hour_ist"].between(0, 3))
        & orders["created_at_utc"].notna()
    ][["customer_id", "created_at_utc"]].copy()

    experiment = experiment.merge(
        assignment[
            ["customer_id", "experiment_group", "assigned_at"]
        ],
        on="customer_id",
        how="inner"
    )

    experiment = experiment[
        experiment["created_at_utc"] >= experiment["assigned_at"]
    ]

    customer_counts = (
        experiment.groupby(["customer_id", "experiment_group"])
        .size()
        .reset_index(name="night_orders")
    )

    # Include assigned users with zero qualifying Night orders.
    users = assignment[
        ["customer_id", "experiment_group"]
    ].merge(
        customer_counts,
        on=["customer_id", "experiment_group"],
        how="left"
    )

    users["night_orders"] = users["night_orders"].fillna(0)

    # Customer IDs are used only in memory and are NOT exported.
    ab_summary = (
        users.groupby("experiment_group")
        .agg(
            assigned_users=("night_orders", "size"),
            total_night_orders=("night_orders", "sum"),
            sum_squared_night_orders=(
                "night_orders",
                lambda values: (values ** 2).sum()
            )
        )
        .reset_index()
    )

    ab_summary["avg_night_orders"] = (
        ab_summary["total_night_orders"]
        / ab_summary["assigned_users"]
    )

    # ---------------- WRITE PUBLIC DATABASE ----------------

    if PUBLIC_DB.exists():
        PUBLIC_DB.unlink()

    with sqlite3.connect(PUBLIC_DB) as conn:
        orders_agg.to_sql(
            "orders_agg", conn, if_exists="replace", index=False
        )
        ab_summary.to_sql(
            "ab_summary", conn, if_exists="replace", index=False
        )

    print("\nPUBLIC DATABASE CREATED SUCCESSFULLY")
    print("Location:", PUBLIC_DB)
    print("Aggregated order rows:", len(orders_agg))
    print("\nA/B SUMMARY:")
    print(ab_summary.round(4).to_string(index=False))

    print("\nExported tables:")
    print("- orders_agg")
    print("- ab_summary")
    print("\nCustomer IDs and individual order IDs were not exported.")


if __name__ == "__main__":
    main()
