"""
المرحلة 3: تنسيق تقرير KPIs بشكل احترافي بـopenpyxl.

Input : reports/air_cargo_kpis.xlsx
Output: reports/air_cargo_kpis_formatted.xlsx
"""

from pathlib import Path

from openpyxl import load_workbook
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

BASE = Path(__file__).resolve().parents[1]
INPUT = BASE / "reports" / "air_cargo_kpis.xlsx"
OUTPUT = BASE / "reports" / "air_cargo_kpis_formatted.xlsx"

NAVY = "1F4E79"
LIGHT_BLUE = "D9EAF7"
WHITE = "FFFFFF"
RED_FILL = PatternFill("solid", fgColor="FCE4E4")
GREEN_FILL = PatternFill("solid", fgColor="E2F0D9")


def style_sheet(ws):
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.freeze_panes = "A2"
    if ws.max_row > 1 and ws.max_column > 1:
        ws.auto_filter.ref = ws.dimensions

    for cell in ws[1]:
        cell.font = Font(name="Calibri", bold=True, color=WHITE, size=11)
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 30

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name="Calibri", size=11)
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            if cell.row % 2 == 0:
                cell.fill = PatternFill("solid", fgColor="F2F7FB")

    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        max_len = max(
            (len(str(c.value)) for c in ws[letter] if c.value is not None),
            default=10,
        )
        ws.column_dimensions[letter].width = min(max(max_len + 3, 13), 34)


def number_format(ws, headers, fmt):
    header_map = {c.value: c.column for c in ws[1]}
    for header in headers:
        if header not in header_map:
            continue
        col = header_map[header]
        for row in range(2, ws.max_row + 1):
            ws.cell(row=row, column=col).number_format = fmt


def main():
    wb = load_workbook(INPUT)

    for ws in wb.worksheets:
        style_sheet(ws)
        number_format(ws, ["chargeable_kg", "gross_weight_kg", "volumetric_weight_kg",
                           "chargeable_weight_kg", "capacity_kg", "booked_kg"], '#,##0.0')
        number_format(ws, ["revenue_usd", "yield_usd_per_kg", "rate_per_kg_usd"], '$#,##0.00')
        number_format(ws, ["avg_delay_hours", "delay_hours", "load_factor_pct"], '0.0')

    summary = wb["summary"]
    summary.column_dimensions["A"].width = 42
    summary.column_dimensions["B"].width = 24
    for row in range(2, summary.max_row + 1):
        summary.cell(row=row, column=1).font = Font(name="Calibri", bold=True, size=12)
        summary.cell(row=row, column=2).font = Font(name="Calibri", bold=True, size=12, color=NAVY)
        summary.cell(row=row, column=2).alignment = Alignment(horizontal="center")

    for sheet_name in ["by_destination", "by_status", "top_customers", "by_commodity"]:
        ws = wb[sheet_name]
        headers = {c.value: c.column_letter for c in ws[1]}
        if "avg_delay_hours" in headers and ws.max_row > 2:
            col = headers["avg_delay_hours"]
            ws.conditional_formatting.add(
                f"{col}2:{col}{ws.max_row}",
                ColorScaleRule(start_type="min", start_color="E2F0D9",
                               end_type="max", end_color="F4B084"),
            )

    alerts = wb["alerts"]
    headers = {c.value: c.column_letter for c in alerts[1]}
    if "delay_hours" in headers:
        col = headers["delay_hours"]
        alerts.conditional_formatting.add(
            f"{col}2:{col}{alerts.max_row}",
            CellIsRule(operator="greaterThan", formula=["24"], fill=RED_FILL),
        )
    if "alert_reason" in headers:
        alerts.column_dimensions[headers["alert_reason"]].width = 38

    flights = wb["over_capacity_flights"]
    headers = {c.value: c.column_letter for c in flights[1]}
    if "load_factor_pct" in headers:
        col = headers["load_factor_pct"]
        flights.conditional_formatting.add(
            f"{col}2:{col}{flights.max_row}",
            CellIsRule(operator="greaterThan", formula=["105"], fill=RED_FILL),
        )

    wb.active = wb["summary"]
    wb.save(OUTPUT)
    print(f"اتكتب التقرير المنسق: {OUTPUT.name}")


if __name__ == "__main__":
    main()
