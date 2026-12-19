"""Step 1: explore the operational files before cleaning anything."""

from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"

for name in ["shipments.csv", "shipment_events.csv", "flights.csv", "customers.csv"]:
    df = pd.read_csv(RAW / name)
    print("=" * 70)
    print(name, df.shape)
    print("Columns:", list(df.columns))
    print("Missing values:")
    print(df.isna().sum()[df.isna().sum() > 0])
    print(df.head(3).to_string(index=False))
