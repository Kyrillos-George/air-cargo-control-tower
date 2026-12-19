"""
المرحلة 2: KPIs وتنبيهات تشغيلية من الشحنات السليمة.

Input : data/processed/shipments_clean.csv
        data/raw/flights.csv
Output: reports/air_cargo_kpis.xlsx
        reports/kpi_summary.txt
"""

from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
CLEAN_FILE = BASE / "data" / "processed" / "shipments_clean.csv"
FLIGHTS_FILE = BASE / "data" / "raw" / "flights.csv"
REPORTS = BASE / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)


def grouped(df, column):
    out = (
        df.groupby(column)
        .agg(
            shipments=("awb_number", "count"),
            chargeable_kg=("chargeable_weight_kg", "sum"),
            revenue_usd=("revenue_usd", "sum"),
            avg_delay_hours=("delay_hours", "mean"),
        )
        .reset_index()
    )
    out["yield_usd_per_kg"] = out["revenue_usd"] / out["chargeable_kg"]
    return out.sort_values("revenue_usd", ascending=False).round(2)


def main():
    df = pd.read_csv(
        CLEAN_FILE,
        parse_dates=["booking_date", "cutoff_time", "planned_departure", "promised_delivery"],
    )
    flights = pd.read_csv(FLIGHTS_FILE, parse_dates=["scheduled_departure", "scheduled_arrival"])

    total_shipments = len(df)
    total_kg = df["chargeable_weight_kg"].sum()
    total_revenue = df["revenue_usd"].sum()
    delivered = df[df["current_status"] == "DELIVERED"]
    on_time_rate = (delivered["delay_hours"] <= 0).mean() * 100 if len(delivered) else 0
    delayed = df[df["delay_hours"] > 0]

    by_destination = grouped(df, "destination")
    by_status = grouped(df, "current_status")
    by_customer = grouped(df, "customer_id").head(15)
    by_commodity = grouped(df, "commodity")

    alerts = df[
        (df["delay_hours"] > 8)
        | (df["current_status"].isin(["ON_HOLD", "OFFLOADED"]))
        | (df["customs_status"] == "HOLD")
    ].copy()

    def alert_reason(row):
        reasons = []
        if row["delay_hours"] > 8:
            reasons.append(f"تأخير {row['delay_hours']:.1f} ساعة")
        if row["current_status"] == "ON_HOLD":
            reasons.append("الشحنة ON_HOLD")
        if row["current_status"] == "OFFLOADED":
            reasons.append("الشحنة OFFLOADED")
        if row["customs_status"] == "HOLD":
            reasons.append("حجز جمركي")
        return "; ".join(reasons)

    alerts["alert_reason"] = alerts.apply(alert_reason, axis=1)
    alerts = alerts.sort_values("delay_hours", ascending=False)

    flights["load_factor_pct"] = flights["booked_kg"] / flights["capacity_kg"] * 100
    over_capacity = flights[flights["load_factor_pct"] > 100].sort_values(
        "load_factor_pct", ascending=False
    )

    summary = pd.DataFrame(
        [
            ("إجمالي الشحنات السليمة", f"{total_shipments:,}"),
            ("إجمالي الوزن القابل للمحاسبة (kg)", f"{total_kg:,.1f}"),
            ("إجمالي الإيراد (USD)", f"{total_revenue:,.2f}"),
            ("متوسط Yield (USD/kg)", f"{total_revenue / total_kg:.2f}"),
            ("شحنات تم تسليمها", f"{len(delivered):,}"),
            ("نسبة التسليم في الموعد %", f"{on_time_rate:.1f}"),
            ("شحنات متأخرة", f"{len(delayed):,}"),
            ("تنبيهات تشغيلية", f"{len(alerts):,}"),
            ("رحلات فوق السعة", f"{len(over_capacity):,}"),
        ],
        columns=["المؤشر", "القيمة"],
    )

    output = REPORTS / "air_cargo_kpis.xlsx"
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="summary", index=False)
        by_destination.to_excel(writer, sheet_name="by_destination", index=False)
        by_status.to_excel(writer, sheet_name="by_status", index=False)
        by_customer.to_excel(writer, sheet_name="top_customers", index=False)
        by_commodity.to_excel(writer, sheet_name="by_commodity", index=False)
        alerts.to_excel(writer, sheet_name="alerts", index=False)
        over_capacity.to_excel(writer, sheet_name="over_capacity_flights", index=False)

    text = "\n".join(f"{row['المؤشر']}: {row['القيمة']}" for _, row in summary.iterrows())
    (REPORTS / "kpi_summary.txt").write_text(text + "\n", encoding="utf-8")
    print(text)
    print(f"\nاتكتب التقرير: {output.name}")


if __name__ == "__main__":
    main()
