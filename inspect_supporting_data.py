
import pandas as pd
from pathlib import Path

folder = Path("data/raw/extracted")

files = [
    "customers.csv",
    "experiment_assignment.csv",
    "stores.csv",
    "riders.csv",
    "cost_rider_by_hour.csv"
]

for file in files:
    print("\n" + "=" * 65)
    print(f"FILE: {file}")
    print("=" * 65)

    df = pd.read_csv(folder / file)

    print("\nShape:", df.shape)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nFirst 5 rows:")
    print(df.head().to_string(index=False))

    print("\nDuplicate complete rows:", df.duplicated().sum())

print("\nALL SUPPORTING DATASETS INSPECTED")
