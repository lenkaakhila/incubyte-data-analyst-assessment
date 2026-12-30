
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

web = pd.read_csv(raw / "orders_web.csv")

web["order_ts_utc"] = pd.to_datetime(
    web["order_ts"], utc=True, errors="coerce"
)

web["reporting_datetime"] = web["order_ts_utc"].dt.tz_convert(
    "Asia/Kolkata"
)

web["reporting_date"] = web["reporting_datetime"].dt.date

future = web[
    web["reporting_date"] > pd.to_datetime("2026-03-31").date()
].copy()

print("=" * 60)
print("WEB ORDERS AFTER FY26")
print("=" * 60)

print("Rows:", len(future))
print("\nOrder details:")

columns = [
    "order_id",
    "customer_id",
    "order_ts",
    "reporting_datetime",
    "country_code",
    "currency",
    "status",
    "order_total"
]

print(future[columns].sort_values("reporting_datetime").to_string(index=False))
