
import pandas as pd
from pathlib import Path

base = Path("data")

orders = pd.read_csv(base / "processed/orders_clean.csv")
customers = pd.read_csv(base / "raw/extracted/customers.csv")

# ----------------------------------
# A. INVESTIGATE UNMATCHED CUSTOMERS
# ----------------------------------

print("\n========== UNMATCHED CUSTOMER AUDIT ==========")

unmatched = orders[
    ~orders["customer_id"].isin(customers["customer_id"])
].copy()

print("Unmatched order rows:", len(unmatched))
print("Unique unmatched customer IDs:",
      unmatched["customer_id"].nunique())

print("\nBy order status:")
print(unmatched["status"].value_counts(dropna=False))

print("\nBy test order flag:")
print(unmatched["is_test"].value_counts(dropna=False))

print("\nBy source system:")
print(unmatched["source_system"].value_counts(dropna=False))

print("\nStatus vs test flag:")
print(pd.crosstab(unmatched["status"], unmatched["is_test"]))

print("\nSample unmatched orders:")
print(
    unmatched[
        ["order_id", "customer_id", "status",
         "is_test", "source_system", "city"]
    ].head(15).to_string(index=False)
)

# ----------------------------------
# B. FIX MIXED TIMESTAMP PARSING
# ----------------------------------

print("\n========== TIMESTAMP NORMALIZATION ==========")

app_mask = orders["source_system"].eq("app")
legacy_mask = orders["source_system"].eq("legacy_pos")

print("App rows:", app_mask.sum())
print("Legacy POS rows:", legacy_mask.sum())
print("Unknown source rows:", (~(app_mask | legacy_mask)).sum())

normalized = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, UTC]"
)

# App timestamps are assumed to be Asia/Kolkata local time
app_time = pd.to_datetime(
    orders.loc[app_mask, "created_at"],
    format="mixed",
    errors="coerce"
)

app_time = (
    app_time.dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

normalized.loc[app_mask] = app_time.astype("datetime64[ns, UTC]")

# Legacy POS timestamps are already UTC
legacy_time = pd.to_datetime(
    orders.loc[legacy_mask, "created_at"],
    format="mixed",
    errors="coerce",
    utc=True
)

normalized.loc[legacy_mask] = legacy_time.astype("datetime64[ns, UTC]")

print("\nTotal rows:", len(orders))
print("Successfully parsed:", normalized.notna().sum())
print("Invalid timestamps:", normalized.isna().sum())

print("\nNormalized UTC date range:")
print("Minimum:", normalized.min())
print("Maximum:", normalized.max())

print("\nInvalid timestamps by source:")
print(
    orders.loc[normalized.isna(), "source_system"]
    .value_counts(dropna=False)
)

print("\nSample normalized timestamps:")
print(
    pd.DataFrame({
        "source_system": orders["source_system"],
        "original_timestamp": orders["created_at"],
        "normalized_utc": normalized
    }).head(10).to_string(index=False)
)

print("\nINVESTIGATION COMPLETE")
