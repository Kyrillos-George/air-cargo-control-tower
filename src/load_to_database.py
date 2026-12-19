"""
المرحلة 4: تحميل البيانات النظيفة إلى قاعدة بيانات SQLite.

Input : data/processed/shipments_clean.csv
        data/raw/shipment_events.csv
        data/raw/flights.csv
        data/raw/customers.csv
Output: data/air_cargo.db
"""

from pathlib import Path
import sqlite3

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DB_FILE = BASE / "data" / "air_cargo.db"


def main():
    shipments = pd.read_csv(BASE / "data" / "processed" / "shipments_clean.csv")
    events = pd.read_csv(BASE / "data" / "raw" / "shipment_events.csv")
    flights = pd.read_csv(BASE / "data" / "raw" / "flights.csv")
    customers = pd.read_csv(BASE / "data" / "raw" / "customers.csv")

    # الأحداث الخاصة بالشحنات السليمة فقط، حتى تبقى العلاقات متسقة.
    valid_awbs = set(shipments["awb_number"])
    events = events[events["awb_number"].isin(valid_awbs)].copy()

    with sqlite3.connect(DB_FILE) as conn:
        shipments.to_sql("shipments", conn, if_exists="replace", index=False)
        events.to_sql("shipment_events", conn, if_exists="replace", index=False)
        flights.to_sql("flights", conn, if_exists="replace", index=False)
        customers.to_sql("customers", conn, if_exists="replace", index=False)

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_shipments_awb ON shipments(awb_number)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_events_awb ON shipment_events(awb_number)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_shipments_destination ON shipments(destination)"
        )

        print("Database:", DB_FILE.name)
        for table in ["shipments", "shipment_events", "flights", "customers"]:
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count:,} rows")


if __name__ == "__main__":
    main()
