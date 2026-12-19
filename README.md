# Air Cargo Control Tower

A Python automation project that turns daily air-cargo operational files into validated data, KPIs, an Excel report, a SQLite database, a Streamlit dashboard, and a FastAPI service.

> **Data note:** All operational data in this project is synthetic and generated for learning. It contains no internal airline data, real customers, or real air waybills.

## What it does

```text
CSV operational files
        ↓
Data validation and cleaning
        ↓
Operational KPIs and alerts
        ↓
Formatted Excel report
        ↓
SQLite database
        ↓
Streamlit dashboard + FastAPI
        ↓
Scheduled daily pipeline with logs
```

The pipeline:

1. Validates 3,000 generated shipments and separates valid records from data-quality errors.
2. Calculates chargeable weight, revenue, yield, on-time performance, delays, alerts, and over-capacity flights.
3. Produces a formatted Excel KPI report with `openpyxl`.
4. Loads shipments, tracking events, flights, and customers into SQLite.
5. Answers operational questions with SQL.
6. Shows KPIs and alerts in a Streamlit dashboard.
7. Exposes KPIs, destinations, alerts, and AWB lookup through FastAPI.
8. Runs as one scheduled pipeline with timestamped logs.

## Current results

| Measure | Result |
| --- | ---: |
| Generated shipments | 3,000 |
| Valid shipments | 2,869 |
| Shipments with data-quality errors | 131 |
| Tracking events loaded | 14,334 |
| Flights | 450 |
| Customers | 40 |
| Chargeable weight | 1,078,906.5 kg |
| Revenue | $3,853,334.71 |
| Yield | $3.57/kg |
| On-time performance | 61.5% |
| Operational alerts | 1,266 |
| Over-capacity flights | 56 |

## Tech stack

- Python
- pandas
- openpyxl
- SQLite and SQL
- Streamlit
- FastAPI and Uvicorn
- pytest
- Windows Task Scheduler

## Quick start

From the project root:

```powershell
python -m pip install -r requirements.txt
python main.py
```

`main.py` runs validation, KPI calculation, Excel formatting, and database loading in order. Each run creates a timestamped file in `logs/`.

### Dashboard

```powershell
python -m streamlit run src\dashboard.py
```

Then open the local address shown in the terminal, normally:

```text
http://localhost:8501
```

### API

```powershell
python -m uvicorn src.api:app --reload
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Available endpoints:

| Endpoint | Purpose |
| --- | --- |
| `GET /kpis` | Shipment count, chargeable weight, revenue, and average delay |
| `GET /destinations` | Shipments and revenue by destination |
| `GET /alerts` | Delayed, on-hold, offloaded, and customs-hold shipments |
| `GET /shipments/{awb_number}` | One shipment and its tracking events |

Example AWB lookup:

```text
http://127.0.0.1:8000/shipments/077-10000001
```

### Tests

```powershell
python -m pytest -q
```

The tests verify the valid-shipment count and AWB uniqueness, the row counts in all four database tables, and the existence of the formatted KPI report.

## Project structure

```text
air-cargo-control-tower/
├── data/
│   ├── raw/                 # Generated source CSV files
│   ├── processed/           # Clean shipments and validation errors
│   └── air_cargo.db         # SQLite database created by the pipeline
├── docs/
│   └── data-dictionary.md
├── logs/                    # Timestamped pipeline logs
├── reports/                 # KPI and SQL reports
├── src/
│   ├── validate_shipments.py
│   ├── operational_kpis.py
│   ├── format_kpi_report.py
│   ├── load_to_database.py
│   ├── run_sql_queries.py
│   ├── dashboard.py
│   └── api.py
├── tests/
│   └── test_pipeline_outputs.py
├── main.py                  # Runs the complete pipeline
├── requirements.txt
└── run_pipeline.bat         # Entry point for Windows Task Scheduler
```

## Scheduling

On Windows, `run_pipeline.bat` can be scheduled with Task Scheduler to run `main.py` every day. The task should start in the project root so relative paths resolve correctly. A successful scheduled run creates a new log file and returns result `0x0`.

## Roadmap

- Add public aggregate market data for route analysis.
- Move from SQLite to PostgreSQL.
- Add email alerts for pipeline failures and critical operational exceptions.
- Add authentication and deployment for the dashboard and API.
- Add CI checks for tests on every push.

## Author

Built by **Kyrillos George** as a hands-on Python automation and air-cargo operations project.
