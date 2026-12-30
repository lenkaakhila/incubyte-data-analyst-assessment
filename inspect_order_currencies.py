import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

web = pd.read_csv(raw / "orders_web.csv")

print("=" * 55)
print("WEB ORDER CURRENCY INVESTIGATION")
print("=" * 55)

print("\nCurrency frequency:")
print(web["currency"].value_counts(dropna=False))

missing = web[web["currency"].isna()]

print("\nOrders with missing currency:", len(missing))

print("\nMissing-currency orders by country:")
print(missing["country_code"].value_counts(dropna=False))

print("\nDetails of missing-currency orders:")
print(
    missing[
        ["order_id", "order_ts", "country_code", "status",
         "subtotal", "discount", "shipping", "order_total"]
    ].to_string(index=False)
)