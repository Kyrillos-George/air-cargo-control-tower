"""
المرحلة 6: API بـFastAPI فوق قاعدة بيانات الشحن الجوي.

تشغيل:
    python -m uvicorn src.api:app --reload
ثم افتح:
    http://127.0.0.1:8000/docs
"""

from pathlib import Path
import sqlite3

from fastapi import FastAPI, HTTPException

BASE = Path(__file__).resolve().parents[1]
DB_FILE = BASE / "data" / "air_cargo.db"

app = FastAPI(title="Air Cargo Control Tower API")


def query(sql, params=()):
    with sqlite3.connect(DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params).fetchall()]


@app.get("/")
def home():
    return {
        "message": "Air Cargo Control Tower API",
        "endpoints": ["/kpis", "/shipments/{awb_number}", "/alerts", "/destinations"],
    }


@app.get("/kpis")
def kpis():
    rows = query(
        """
        SELECT COUNT(*) AS shipments,
               ROUND(SUM(chargeable_weight_kg), 1) AS chargeable_kg,
               ROUND(SUM(revenue_usd), 2) AS revenue_usd,
               ROUND(AVG(delay_hours), 2) AS avg_delay_hours
        FROM shipments
        """
    )
    return rows[0]


@app.get("/destinations")
def destinations():
    return query(
        """
        SELECT destination, COUNT(*) AS shipments,
               ROUND(SUM(revenue_usd), 2) AS revenue_usd
        FROM shipments
        GROUP BY destination
        ORDER BY revenue_usd DESC
        """
    )


@app.get("/alerts")
def alerts(limit: int = 20):
    return query(
        """
        SELECT awb_number, origin, destination, commodity, current_status,
               delay_hours, customs_status, revenue_usd
        FROM shipments
        WHERE delay_hours > 8
           OR current_status IN ('ON_HOLD', 'OFFLOADED')
           OR customs_status = 'HOLD'
        ORDER BY delay_hours DESC
        LIMIT ?
        """,
        (limit,),
    )


@app.get("/shipments/{awb_number}")
def shipment(awb_number: str):
    rows = query("SELECT * FROM shipments WHERE awb_number = ?", (awb_number,))
    if not rows:
        raise HTTPException(status_code=404, detail="Shipment not found")
    events = query(
        """
        SELECT milestone, event_time, location, source_system
        FROM shipment_events
        WHERE awb_number = ?
        ORDER BY event_time
        """,
        (awb_number,),
    )
    return {"shipment": rows[0], "events": events}
