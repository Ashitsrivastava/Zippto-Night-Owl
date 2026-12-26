
import pandas as pd
from pathlib import Path

raw_path = Path("data/raw/extracted/orders.csv")
output_path = Path("data/processed/orders_city_cleaned.csv")

print("Loading dataset...")
df = pd.read_csv(raw_path)

# Standardization mapping
city_mapping = {
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "blr": "Bengaluru",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad"
}

# Normalize city names
city_key = (
    df["city"]
    .astype("string")
    .str.strip()
    .str.lower()
)

df["city"] = city_key.map(city_mapping)

# Validate unknown values
print("\n========== CITY VALIDATION ==========")

unknown = df["city"].isna()

print("Unknown city rows:", unknown.sum())

if unknown.any():
    print("Unknown values:")
    print(
        df.loc[unknown, "city"]
    )

    raise ValueError("Unknown city values found. Review before saving.")

print("\n========== CLEANED CITY DISTRIBUTION ==========")
print(df["city"].value_counts())

# Save separately; raw data remains untouched
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print("\nSaved:", output_path)
print("Original rows:", len(pd.read_csv(raw_path)))
print("Cleaned rows:", len(df))
print("\nCITY CLEANING COMPLETE")
