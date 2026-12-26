
import pandas as pd
from pathlib import Path

BASE = Path("data/processed")

print("Loading data...")

orders = pd.read_csv(BASE / "orders_analysis.csv")
experiment = pd.read_csv("data/raw/extracted/experiment_assignment.csv")

orders["created_at_utc"] = pd.to_datetime(
    orders["created_at_utc"], utc=True
)
experiment["assigned_at"] = pd.to_datetime(
    experiment["assigned_at"], utc=True
)

print("Joining experiment data...")

data = orders.merge(
    experiment[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

pre = data[data["created_at_utc"] < data["assigned_at"]].copy()
post = data[data["created_at_utc"] >= data["assigned_at"]].copy()

def customer_metrics(df, period):

    print(f"Calculating {period} metrics...")

    df = df.copy()

    df["delivered_orders"] = (df["status"] == "DELIVERED").astype(int)
    df["refunded_orders"] = (df["status"] == "REFUNDED").astype(int)
    df["cancelled_orders"] = (df["status"] == "CANCELLED").astype(int)

    df["delivered_gmv"] = df["gmv"].where(
        df["status"] == "DELIVERED", 0
    )
    df["refunded_gmv"] = df["gmv"].where(
        df["status"] == "REFUNDED", 0
    )
    df["delivered_discount"] = df["discount"].where(
        df["status"] == "DELIVERED", 0
    )
    df["delivered_delivery_fee"] = df["delivery_fee"].where(
        df["status"] == "DELIVERED", 0
    )

    result = df.groupby("customer_id").agg(
        total_orders=("order_id", "count"),
        delivered_orders=("delivered_orders", "sum"),
        refunded_orders=("refunded_orders", "sum"),
        cancelled_orders=("cancelled_orders", "sum"),
        delivered_gmv=("delivered_gmv", "sum"),
        refunded_gmv=("refunded_gmv", "sum"),
        delivered_discount=("delivered_discount", "sum"),
        delivered_delivery_fee=("delivered_delivery_fee", "sum")
    )

    result.columns = [f"{c}_{period}" for c in result.columns]

    return result


pre_metrics = customer_metrics(pre, "pre")
post_metrics = customer_metrics(post, "post")

print("Building customer-level dataset...")

customer_base = experiment[
    ["customer_id", "experiment_group"]
].drop_duplicates().set_index("customer_id")

customer_base = customer_base.join(pre_metrics).join(post_metrics)
customer_base = customer_base.fillna(0)

for period in ["pre", "post"]:
    customer_base[f"active_{period}"] = (
        customer_base[f"total_orders_{period}"] > 0
    ).astype(int)

print("Generating group summary...")

summary = customer_base.groupby("experiment_group").agg(
    customers=("experiment_group", "size"),
    active_customers=("active_post", "sum"),
    active_customer_rate=("active_post", "mean"),
    avg_orders_per_customer=("total_orders_post", "mean"),
    avg_delivered_per_customer=("delivered_orders_post", "mean"),
    avg_refunded_per_customer=("refunded_orders_post", "mean"),
    avg_cancelled_per_customer=("cancelled_orders_post", "mean"),
    avg_delivered_gmv_per_customer=("delivered_gmv_post", "mean"),
    avg_refunded_gmv_per_customer=("refunded_gmv_post", "mean"),
    avg_discount_per_customer=("delivered_discount_post", "mean"),
    avg_delivery_fee_per_customer=("delivered_delivery_fee_post", "mean"),
    pre_active_rate=("active_pre", "mean"),
    pre_avg_orders=("total_orders_pre", "mean")
)

summary["active_customer_rate"] *= 100
summary["pre_active_rate"] *= 100

print("\n========== EXPERIMENT GROUP SIZES ==========")
print(experiment["experiment_group"].value_counts())

print("\n========== ORDER PERIOD ==========")
print("Pre-experiment orders:", len(pre))
print("Post-experiment orders:", len(post))
print("First order:", orders["created_at_utc"].min())
print("Last order:", orders["created_at_utc"].max())
print("Assignment date:", experiment["assigned_at"].min())

print("\n========== A/B TEST CUSTOMER-LEVEL SUMMARY ==========")
print(summary.round(2).to_string())

print("\n========== POST-EXPERIMENT ORDER STATUS ==========")
print(
    post.groupby(["experiment_group", "status"])
    .size()
    .unstack(fill_value=0)
    .to_string()
)

customer_base.reset_index().to_csv(
    BASE / "ab_test_customer_metrics.csv", index=False
)

summary.to_csv(BASE / "ab_test_group_summary.csv")

print("\nA/B TEST ANALYSIS COMPLETE")
