"""
المرحلة 5: Dashboard تفاعلي بـStreamlit.

تشغيل:
    python -m streamlit run src/dashboard.py
"""

from pathlib import Path
import sqlite3

import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parents[1]
DB_FILE = BASE / "data" / "air_cargo.db"

st.set_page_config(page_title="Air Cargo Control Tower", layout="wide")
st.title("✈️ Air Cargo Control Tower")
st.caption("Dashboard تشغيلي للشحن الجوي — بيانات تعليمية واقعية التركيب")


@st.cache_data
def load_data():
    with sqlite3.connect(DB_FILE) as conn:
        shipments = pd.read_sql_query(
            "SELECT * FROM shipments", conn,
            parse_dates=["booking_date", "cutoff_time", "planned_departure", "promised_delivery"],
        )
        flights = pd.read_sql_query("SELECT * FROM flights", conn)
    return shipments, flights


df, flights = load_data()

st.sidebar.header("الفلاتر")
destinations = st.sidebar.multiselect(
    "الوجهة", sorted(df["destination"].dropna().unique())
)
statuses = st.sidebar.multiselect(
    "الحالة", sorted(df["current_status"].dropna().unique())
)
commodities = st.sidebar.multiselect(
    "نوع البضاعة", sorted(df["commodity"].dropna().unique())
)

filtered = df.copy()
if destinations:
    filtered = filtered[filtered["destination"].isin(destinations)]
if statuses:
    filtered = filtered[filtered["current_status"].isin(statuses)]
if commodities:
    filtered = filtered[filtered["commodity"].isin(commodities)]

total_kg = filtered["chargeable_weight_kg"].sum()
total_revenue = filtered["revenue_usd"].sum()
delivered = filtered[filtered["current_status"] == "DELIVERED"]
on_time = (delivered["delay_hours"] <= 0).mean() * 100 if len(delivered) else 0
alerts = filtered[
    (filtered["delay_hours"] > 8)
    | filtered["current_status"].isin(["ON_HOLD", "OFFLOADED"])
    | (filtered["customs_status"] == "HOLD")
]

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("الشحنات", f"{len(filtered):,}")
c2.metric("الوزن القابل للمحاسبة", f"{total_kg:,.0f} kg")
c3.metric("الإيراد", f"${total_revenue:,.0f}")
c4.metric("التسليم في الموعد", f"{on_time:.1f}%")
c5.metric("تنبيهات", f"{len(alerts):,}")

left, right = st.columns(2)
with left:
    st.subheader("الإيراد حسب الوجهة")
    chart = (
        filtered.groupby("destination")["revenue_usd"].sum()
        .sort_values(ascending=False).head(10)
    )
    st.bar_chart(chart)
with right:
    st.subheader("الشحنات حسب الحالة")
    st.bar_chart(filtered["current_status"].value_counts())

st.subheader("بحث برقم AWB")
awb = st.text_input("اكتب رقم AWB كاملًا أو جزءًا منه")
if awb:
    result = df[df["awb_number"].str.contains(awb.strip(), case=False, na=False)]
    st.dataframe(result, use_container_width=True)
    if len(result) == 1:
        with sqlite3.connect(DB_FILE) as conn:
            events = pd.read_sql_query(
                "SELECT milestone, event_time, location, source_system "
                "FROM shipment_events WHERE awb_number = ? ORDER BY event_time",
                conn, params=[result.iloc[0]["awb_number"]],
            )
        st.subheader("أحداث التتبع")
        st.dataframe(events, use_container_width=True)

st.subheader("أهم التنبيهات التشغيلية")
st.dataframe(
    alerts.sort_values("delay_hours", ascending=False)[
        ["awb_number", "origin", "destination", "commodity", "current_status",
         "delay_hours", "customs_status", "revenue_usd"]
    ].head(50),
    use_container_width=True,
)

st.subheader("رحلات فوق السعة")
flights["load_factor_pct"] = flights["booked_kg"] / flights["capacity_kg"] * 100
st.dataframe(
    flights[flights["load_factor_pct"] > 100]
    .sort_values("load_factor_pct", ascending=False)
    .head(30),
    use_container_width=True,
)
