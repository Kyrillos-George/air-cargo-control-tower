"""
نقطة تشغيل واحدة للمشروع كله.

يشغّل المراحل بالترتيب:
1. validate_shipments
2. operational_kpis
3. format_kpi_report
4. load_to_database

تشغيل من فولدر المشروع:
    python main.py
"""

from datetime import datetime
from pathlib import Path
import logging
import sys

BASE = Path(__file__).resolve().parent
SRC = BASE / "src"
LOGS = BASE / "logs"
LOGS.mkdir(exist_ok=True)
sys.path.insert(0, str(SRC))

import format_kpi_report
import load_to_database
import operational_kpis
import validate_shipments

log_file = LOGS / f"pipeline_{datetime.now():%Y%m%d_%H%M%S}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("air_cargo_pipeline")

STAGES = [
    ("تنظيف وفحص الشحنات", validate_shipments.main),
    ("حساب KPIs والتنبيهات", operational_kpis.main),
    ("تنسيق تقرير Excel", format_kpi_report.main),
    ("تحميل قاعدة البيانات", load_to_database.main),
]


def main():
    logger.info("بدأ تشغيل Air Cargo Control Tower")
    for name, stage in STAGES:
        logger.info("بدء مرحلة: %s", name)
        try:
            stage()
        except Exception:
            logger.exception("فشلت مرحلة: %s", name)
            raise
        logger.info("خلصت مرحلة: %s", name)
    logger.info("خلص تشغيل المشروع بنجاح")
    logger.info("ملف اللوج: %s", log_file.name)


if __name__ == "__main__":
    main()
