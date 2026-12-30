import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

web = pd.read_csv(raw / "orders_web.csv")

# Normalize status labels for investigation
web["status_normalized"] = (
    web["status"].astype(str).str.strip().str.lower()
)

print("=" * 55)
print("ORDER STATUS INVESTIGATION")
print("=" * 55)

print("\nOriginal status frequencies:")
print(web["status"].value_counts(dropna=False))

print("\nNormalized status frequencies:")
print(web["status_normalized"].value_counts(dropna=False))

# Parse web order timestamps as UTC
web["order_ts_parsed"] = pd.to_datetime(
    web["order_ts"], errors="coerce", utc=True
)

print("\n" + "=" * 55)
print("ORDER TIMESTAMP INVESTIGATION")
print("=" * 55)

print("\nUnparseable timestamps:",
      web["order_ts_parsed"].isna().sum())

print("\nOrders before 1 April 2024:")
print(
    web[web["order_ts_parsed"] < "2024-04-01"]
    [["order_id", "order_ts", "status"]]
    .to_string(index=False)
)

print("\nOrders after 1 April 2026 06:00 UTC:")
print(
    web[web["order_ts_parsed"] > "2026-04-01 06:00:00+00:00"]
    [["order_id", "order_ts", "status"]]
    .to_string(index=False)
)