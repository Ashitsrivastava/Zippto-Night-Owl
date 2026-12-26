
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw/extracted")

files = [
    "orders.csv",
    "customers.csv",
    "experiment_assignment.csv",
    "stores.csv",
    "riders.csv",
    "cost_rider_by_hour.csv"
]

for file in files:
    print("\n" + "=" * 60)
    print(f"FILE: {file}")
    print("=" * 60)

    file_path = DATA_PATH / file

    if not file_path.exists():
        print("File not found:", file_path)
        continue

    df = pd.read_csv(file_path)

    print("Dataset Shape:", df.shape)
    print("\nColumns:", df.columns.tolist())
    print("\nData Types:\n", df.dtypes)
    print("\nFirst 5 Rows:\n", df.head().to_string())
    print("\nMissing Values:\n", df.isnull().sum())
    print("\nDuplicate Rows:", df.duplicated().sum())

print("\nINSPECTION COMPLETED!")
