
import pandas as pd

file_path = "data/processed/orders_clean.csv"
df = pd.read_csv(file_path)

print("========== DATASET VALIDATION ==========")

print("\nShape:", df.shape)
print("Unique order IDs:", df["order_id"].nunique())
print("Duplicate order IDs:", df["order_id"].duplicated().sum())

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== ORDER STATUS ==========")
print(df["status"].value_counts(dropna=False))

print("\n========== CITY DISTRIBUTION ==========")
print(df["city"].value_counts(dropna=False))

print("\n========== NEGATIVE GMV BY STATUS ==========")
print(
    df[df["gmv"] < 0]
    .groupby("status")
    .size()
)

print("\n========== DELIVERY TIME MISSING BY STATUS ==========")
print(
    df.assign(
        missing_delivery_time=df["delivered_minutes"].isna()
    )
    .groupby("status")["missing_delivery_time"]
    .value_counts()
    .unstack(fill_value=0)
)

print("\n========== NUMERIC SUMMARY ==========")
print(
    df[[
        "gmv",
        "discount",
        "delivery_fee",
        "promised_minutes",
        "delivered_minutes"
    ]].describe()
)

print("\nVALIDATION COMPLETE")
