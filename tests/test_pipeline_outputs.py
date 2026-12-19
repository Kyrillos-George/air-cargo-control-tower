from pathlib import Path
import sqlite3

import pandas as pd

BASE = Path(__file__).resolve().parents[1]


def test_clean_shipments_count():
    df = pd.read_csv(BASE / "data" / "processed" / "shipments_clean.csv")
    assert len(df) == 2869
    assert df["awb_number"].is_unique


def test_database_tables():
    with sqlite3.connect(BASE / "data" / "air_cargo.db") as conn:
        counts = {
            table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ["shipments", "shipment_events", "flights", "customers"]
        }
    assert counts == {
        "shipments": 2869,
        "shipment_events": 14334,
        "flights": 450,
        "customers": 40,
    }


def test_kpi_report_exists():
    assert (BASE / "reports" / "air_cargo_kpis_formatted.xlsx").exists()
