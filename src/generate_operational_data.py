"""Generate realistic air-cargo operational data for learning.

This is synthetic data modelled on real air-cargo concepts (AWB, origin,
destination, pieces, gross/volumetric/chargeable weight, commodity,
handling codes, flight, milestones, SLA, revenue). It is NOT EgyptAir data
and contains no real customer or shipment records.
"""

from pathlib import Path
import random
from datetime import datetime, timedelta

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
random.seed(42)

AIRPORTS = ["CAI", "DXB", "FRA", "LHR", "CDG", "IST", "RUH", "JED", "KWI", "DOH", "AMS", "JFK"]
COMMODITIES = [
    ("GEN", "General cargo"), ("PER", "Perishables"), ("PIL", "Pharmaceuticals"),
    ("ELE", "Electronics"), ("GAR", "Garments"), ("MCH", "Machinery parts"),
    ("DGR", "Dangerous goods"), ("VAL", "Valuable cargo"),
]
CUSTOMERS = [f"CUST-{i:03d}" for i in range(1, 41)]
AGENTS = [f"AGT-{i:03d}" for i in range(1, 26)]
STATUSES = ["BOOKED", "RECEIVED", "SCREENED", "BUILT_UP", "DEPARTED", "ARRIVED", "DELIVERED", "ON_HOLD", "OFFLOADED"]

start = datetime(2026, 10, 1, 6, 0)
shipments, events, flights = [], [], []

# Flight schedule/capacity table
flight_no = 700
for day in range(75):
    for dest in random.sample(AIRPORTS[1:], 6):
        flight_no += random.choice([1, 2, 3])
        dep = start + timedelta(days=day, hours=random.randint(0, 16), minutes=random.choice([0, 15, 30, 45]))
        capacity = random.choice([18000, 25000, 42000, 65000, 95000])
        flights.append({
            "flight_id": f"MS{flight_no}-{dep:%Y%m%d}",
            "flight_number": f"MS{flight_no}",
            "origin": "CAI",
            "destination": dest,
            "scheduled_departure": dep,
            "scheduled_arrival": dep + timedelta(hours=random.randint(2, 11)),
            "aircraft_type": random.choice(["A330-200F", "B777-300ER", "A321neo", "B787-9"]),
            "capacity_kg": capacity,
            "booked_kg": round(capacity * random.uniform(0.45, 1.08), 1),
        })
flights_df = pd.DataFrame(flights)

for i in range(1, 3001):
    dest = random.choice(AIRPORTS[1:])
    origin = "CAI" if random.random() < 0.82 else random.choice([a for a in AIRPORTS if a != dest])
    if origin == dest:
        dest = "DXB"
    code, commodity = random.choices(COMMODITIES, weights=[34, 14, 10, 12, 12, 9, 5, 4])[0]
    pieces = random.randint(1, 180)
    gross = round(random.lognormvariate(5.2, 1.05), 1)
    volumetric = round(gross * random.uniform(0.55, 1.75), 1)
    chargeable = round(max(gross, volumetric), 1)
    booked_at = start + timedelta(days=random.randint(0, 74), hours=random.randint(0, 23), minutes=random.randint(0, 59))
    cutoff = booked_at + timedelta(hours=random.randint(4, 30))
    planned_dep = cutoff + timedelta(hours=random.randint(2, 18))
    promised = planned_dep + timedelta(hours=random.randint(8, 72))
    status = random.choices(STATUSES, weights=[7, 8, 6, 7, 12, 12, 38, 5, 5])[0]
    rate = round(random.uniform(0.85, 5.80), 2)
    revenue = round(chargeable * rate + random.uniform(25, 180), 2)
    awb = f"077-{10000000 + i:08d}"
    delay_hours = round(random.choice([0, 0, 0, random.uniform(1, 8), random.uniform(8, 36)]), 1)

    row = {
        "awb_number": awb,
        "booking_date": booked_at,
        "customer_id": random.choice(CUSTOMERS),
        "agent_id": random.choice(AGENTS),
        "origin": origin,
        "destination": dest,
        "commodity_code": code,
        "commodity": commodity,
        "pieces": pieces,
        "gross_weight_kg": gross,
        "volumetric_weight_kg": volumetric,
        "chargeable_weight_kg": chargeable,
        "rate_per_kg_usd": rate,
        "revenue_usd": revenue,
        "planned_flight": f"MS{random.randint(701, 999)}",
        "cutoff_time": cutoff,
        "planned_departure": planned_dep,
        "promised_delivery": promised,
        "current_status": status,
        "delay_hours": delay_hours,
        "special_handling": random.choice(["", "", "", "PER", "PIL", "DGR", "VAL", "FRAGILE"]),
        "customs_status": random.choice(["CLEARED", "PENDING", "HOLD", "NOT_REQUIRED"]),
    }
    # Intentional data-quality problems for the cleaning stage (~4%)
    r = random.random()
    if r < 0.008:
        row["destination"] = None
    elif r < 0.016:
        row["gross_weight_kg"] = None
    elif r < 0.024:
        row["chargeable_weight_kg"] = -abs(row["chargeable_weight_kg"])
    elif r < 0.032:
        row["origin"] = row["destination"]
    elif r < 0.040 and shipments:
        row["awb_number"] = shipments[-1]["awb_number"]
    shipments.append(row)

    # Milestone events
    milestones = ["BOOKED", "RECEIVED", "SCREENED", "BUILT_UP", "DEPARTED", "ARRIVED", "DELIVERED"]
    upto = {"BOOKED": 0, "RECEIVED": 1, "SCREENED": 2, "BUILT_UP": 3, "DEPARTED": 4,
            "ARRIVED": 5, "DELIVERED": 6, "ON_HOLD": 2, "OFFLOADED": 3}[status]
    t = booked_at
    for m in milestones[: upto + 1]:
        t = t + timedelta(hours=random.uniform(1, 14))
        events.append({"awb_number": row["awb_number"], "milestone": m, "event_time": t,
                       "location": origin if m in milestones[:5] else dest,
                       "source_system": random.choice(["CARGO_SYSTEM", "HANDHELD", "EDI", "MANUAL"])})

shipments_df = pd.DataFrame(shipments)
events_df = pd.DataFrame(events)
customers_df = pd.DataFrame({
    "customer_id": CUSTOMERS,
    "customer_name": [f"Customer {i:02d} Trading" for i in range(1, 41)],
    "segment": [random.choice(["Forwarder", "Direct shipper", "Pharma", "E-commerce"]) for _ in CUSTOMERS],
    "country": [random.choice(["EG", "AE", "SA", "DE", "GB", "TR"]) for _ in CUSTOMERS],
    "credit_limit_usd": [random.choice([10000, 25000, 50000, 100000]) for _ in CUSTOMERS],
})

shipments_df.to_csv(RAW / "shipments.csv", index=False)
events_df.to_csv(RAW / "shipment_events.csv", index=False)
flights_df.to_csv(RAW / "flights.csv", index=False)
customers_df.to_csv(RAW / "customers.csv", index=False)

print(f"shipments: {len(shipments_df):,} rows")
print(f"events:    {len(events_df):,} rows")
print(f"flights:   {len(flights_df):,} rows")
print(f"customers: {len(customers_df):,} rows")
print("Written to", RAW)
