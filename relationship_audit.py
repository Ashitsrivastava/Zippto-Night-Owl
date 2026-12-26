
import pandas as pd
from pathlib import Path

base = Path("data")

orders = pd.read_csv(base / "processed/orders_clean.csv")
customers = pd.read_csv(base / "raw/extracted/customers.csv")
experiment = pd.read_csv(base / "raw/extracted/experiment_assignment.csv")
stores = pd.read_csv(base / "raw/extracted/stores.csv")
riders = pd.read_csv(base / "raw/extracted/riders.csv")
hourly_cost = pd.read_csv(base / "raw/extracted/cost_rider_by_hour.csv")

print("\n========== CUSTOMER RELATIONSHIPS ==========")

print("Orders without customer match:",
      (~orders["customer_id"].isin(customers["customer_id"])).sum())

print("Customers without experiment assignment:",
      (~customers["customer_id"].isin(experiment["customer_id"])).sum())

print("Duplicate customer IDs:", customers["customer_id"].duplicated().sum())
print("Duplicate experiment IDs:", experiment["customer_id"].duplicated().sum())

print("\n========== EXPERIMENT GROUP DISTRIBUTION ==========")
print(experiment["experiment_group"].value_counts(dropna=False))

print("\n========== STORE RELATIONSHIPS ==========")

print("Orders without store match:",
      (~orders["store_id"].isin(stores["store_id"])).sum())

print("\nNight-enabled stores:")
print(stores["night_enabled"].value_counts())

print("\nStores by city and night status:")
print(pd.crosstab(stores["city"], stores["night_enabled"]))

print("\n========== RIDER RELATIONSHIPS ==========")

print("Orders without rider match:",
      (~orders["rider_id"].isin(riders["rider_id"])).sum())

print("\nRiders by city:")
print(riders["city"].value_counts())

print("\n========== CITY CONSISTENCY ==========")

customer_city = orders[["customer_id", "city"]].merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    suffixes=("_order", "_customer")
)

print("Customer/order city mismatches:",
      (customer_city["city_order"] != customer_city["city_customer"]).sum())

store_city = orders[["store_id", "city"]].merge(
    stores[["store_id", "city"]],
    on="store_id",
    suffixes=("_order", "_store")
)

print("Store/order city mismatches:",
      (store_city["city_order"] != store_city["city_store"]).sum())

rider_city = orders[["rider_id", "city"]].merge(
    riders[["rider_id", "city"]],
    on="rider_id",
    suffixes=("_order", "_rider")
)

print("Rider/order city mismatches:",
      (rider_city["city_order"] != rider_city["city_rider"]).sum())

print("\n========== HOURLY RIDER COST ==========")
print(hourly_cost.to_string(index=False))

print("\n========== DATE RANGES ==========")

for name, df, column in [
    ("Orders", orders, "created_at"),
    ("Customers", customers, "signup_date"),
    ("Experiment", experiment, "assigned_at")
]:
    dates = pd.to_datetime(df[column], errors="coerce")
    print(
        name,
        "| Min:", dates.min(),
        "| Max:", dates.max(),
        "| Invalid dates:", dates.isna().sum()
    )

print("\nRELATIONSHIP AUDIT COMPLETE")
