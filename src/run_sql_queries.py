"""
المرحلة 4 (جزء 2): استعلامات SQL تشغيلية على قاعدة البيانات.

Input : data/air_cargo.db
Output: نتائج في الترمينال
"""

from pathlib import Path
import sqlite3

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DB_FILE = BASE / "data" / "air_cargo.db"

QUERIES = {
    "أعلى 5 وجهات في الإيراد": """
        SELECT destination,
               COUNT(*) AS shipments,
               ROUND(SUM(chargeable_weight_kg), 1) AS chargeable_kg,
               ROUND(SUM(revenue_usd), 2) AS revenue_usd
        FROM shipments
        GROUP BY destination
        ORDER BY revenue_usd DESC
        LIMIT 5
    """,
    "الشحنات حسب الحالة": """
        SELECT current_status,
               COUNT(*) AS shipments,
               ROUND(AVG(delay_hours), 2) AS avg_delay_hours
        FROM shipments
        GROUP BY current_status
        ORDER BY shipments DESC
    """,
    "أعلى 5 عملاء في الإيراد": """
        SELECT c.customer_id, c.customer_name, c.segment,
               COUNT(*) AS shipments,
               ROUND(SUM(s.revenue_usd), 2) AS revenue_usd
        FROM shipments s
        JOIN customers c ON c.customer_id = s.customer_id
        GROUP BY c.customer_id, c.customer_name, c.segment
        ORDER BY revenue_usd DESC
        LIMIT 5
    """,
    "رحلات فوق السعة حسب الوجهة": """
        SELECT destination,
               COUNT(*) AS over_capacity_flights,
               ROUND(MAX(booked_kg * 100.0 / capacity_kg), 1) AS max_load_factor_pct
        FROM flights
        WHERE booked_kg > capacity_kg
        GROUP BY destination
        ORDER BY over_capacity_flights DESC
    """,
    "عدد أحداث التتبع لكل Milestone": """
        SELECT milestone, COUNT(*) AS events
        FROM shipment_events
        GROUP BY milestone
        ORDER BY events DESC
    """,
}


def main():
    with sqlite3.connect(DB_FILE) as conn:
        for title, sql in QUERIES.items():
            print("\n" + "=" * 70)
            print(title)
            print(pd.read_sql_query(sql, conn).to_string(index=False))


if __name__ == "__main__":
    main()
