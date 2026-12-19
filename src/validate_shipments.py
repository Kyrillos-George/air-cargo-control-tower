"""
المرحلة 1: تنظيف الشحنات واكتشاف أخطاء جودة البيانات.

Input : data/raw/shipments.csv
Output: data/processed/shipments_clean.csv
        data/processed/shipments_errors.csv
        reports/data_quality_summary.txt
"""

from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW_FILE = BASE / "data" / "raw" / "shipments.csv"
PROCESSED = BASE / "data" / "processed"
REPORTS = BASE / "reports"
PROCESSED.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)


def main():
    df = pd.read_csv(RAW_FILE)

    # 1) توحيد النصوص: إزالة مسافات وتحويل أكواد المطارات والحالات لحروف كبيرة
    text_cols = ["awb_number", "customer_id", "agent_id", "origin", "destination",
                 "commodity_code", "planned_flight", "current_status",
                 "special_handling", "customs_status"]
    for col in text_cols:
        df[col] = df[col].astype("string").str.strip()
    for col in ["origin", "destination", "commodity_code", "current_status", "customs_status"]:
        df[col] = df[col].str.upper()

    # 2) تحويل التواريخ والأرقام لأنواع صحيحة؛ القيم غير الصالحة تصبح NaT/NaN
    date_cols = ["booking_date", "cutoff_time", "planned_departure", "promised_delivery"]
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    number_cols = ["pieces", "gross_weight_kg", "volumetric_weight_kg",
                   "chargeable_weight_kg", "rate_per_kg_usd", "revenue_usd", "delay_hours"]
    for col in number_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 3) قواعد جودة البيانات. كل قاعدة تنتج True عند وجود خطأ.
    expected_chargeable = df[["gross_weight_kg", "volumetric_weight_kg"]].max(axis=1)
    rules = {
        "AWB فارغ": df["awb_number"].isna() | (df["awb_number"] == ""),
        "AWB مكرر": df.duplicated("awb_number", keep=False) & df["awb_number"].notna(),
        "المنشأ فارغ": df["origin"].isna() | (df["origin"] == ""),
        "الوجهة فارغة": df["destination"].isna() | (df["destination"] == ""),
        "المنشأ يساوي الوجهة": df["origin"].notna() & (df["origin"] == df["destination"]),
        "عدد القطع غير صالح": df["pieces"].isna() | (df["pieces"] <= 0),
        "الوزن الفعلي فارغ أو غير صالح": df["gross_weight_kg"].isna() | (df["gross_weight_kg"] <= 0),
        "الوزن الحجمي غير صالح": df["volumetric_weight_kg"].isna() | (df["volumetric_weight_kg"] <= 0),
        "الوزن القابل للمحاسبة غير صالح": df["chargeable_weight_kg"].isna() | (df["chargeable_weight_kg"] <= 0),
        "الوزن القابل للمحاسبة لا يساوي الأكبر بين الفعلي والحجمي":
            (df["chargeable_weight_kg"] - expected_chargeable).abs() > 0.2,
        "الإيراد غير صالح": df["revenue_usd"].isna() | (df["revenue_usd"] < 0),
        "تاريخ الحجز غير صالح": df["booking_date"].isna(),
        "موعد التسليم قبل الإقلاع المخطط": df["promised_delivery"] < df["planned_departure"],
    }

    # 4) تجميع أسباب الخطأ لكل صف في عمود واحد مقروء
    df["data_quality_issues"] = ""
    for issue, mask in rules.items():
        df.loc[mask, "data_quality_issues"] += issue + "; "
    df["data_quality_issues"] = df["data_quality_issues"].str.rstrip("; ")

    errors = df[df["data_quality_issues"] != ""].copy()
    clean = df[df["data_quality_issues"] == ""].drop(columns=["data_quality_issues"]).copy()

    clean.to_csv(PROCESSED / "shipments_clean.csv", index=False)
    errors.to_csv(PROCESSED / "shipments_errors.csv", index=False)

    lines = [
        "تقرير جودة بيانات الشحنات",
        f"إجمالي الشحنات: {len(df):,}",
        f"شحنات سليمة: {len(clean):,}",
        f"شحنات بها أخطاء: {len(errors):,}",
        "",
        "عدد مرات كل خطأ:",
    ]
    for issue, mask in rules.items():
        lines.append(f"- {issue}: {int(mask.sum()):,}")
    summary = "\n".join(lines)
    (REPORTS / "data_quality_summary.txt").write_text(summary + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
