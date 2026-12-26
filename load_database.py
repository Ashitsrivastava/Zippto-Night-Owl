
import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
RAW_DIR = BASE_DIR / "data" / "raw" / "extracted"
DB_PATH = BASE_DIR / "data" / "zippto.db"

FILES = {
    "orders": PROCESSED_DIR / "orders_analysis.csv",
    "customers": RAW_DIR / "customers.csv",
    "experiment_assignment": RAW_DIR / "experiment_assignment.csv",
    "stores": RAW_DIR / "stores.csv",
    "riders": RAW_DIR / "riders.csv",
    "cost_rider_by_hour": RAW_DIR / "cost_rider_by_hour.csv",
}

def load_csv(connection, table, path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    print(f"Loading {table}...", flush=True)

    first_chunk = True
    total = 0

    for chunk in pd.read_csv(path, chunksize=50000):
        chunk.to_sql(
            table,
            connection,
            if_exists="replace" if first_chunk else "append",
            index=False
        )
        total += len(chunk)
        first_chunk = False

    print(f"{table}: {total:,} rows loaded", flush=True)

def main():
    with sqlite3.connect(DB_PATH) as connection:
        for table, path in FILES.items():
            load_csv(connection, table, path)

        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id)",
            "CREATE INDEX IF NOT EXISTS idx_orders_city ON orders(city)",
            "CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status)",
            "CREATE INDEX IF NOT EXISTS idx_assignment_customer ON experiment_assignment(customer_id)"
        ]

        for sql in indexes:
            connection.execute(sql)

        connection.commit()

        print("\nDATABASE VERIFICATION", flush=True)

        for (table,) in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ):
            count = connection.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]
            print(f"{table}: {count:,}", flush=True)

    print("\nDatabase successfully created!", flush=True)

if __name__ == "__main__":
    main()
