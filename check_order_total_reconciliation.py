import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

web = pd.read_csv(raw / "orders_web.csv")

web["expected_total"] = (
    web["subtotal"] - web["discount"] + web["shipping"]
)

web["difference"] = (
    web["order_total"] - web["expected_total"]
)

# Allow a tolerance of 0.01
mismatches = web[web["difference"].abs() > 0.01]

print("=" * 55)
print("WEB ORDER TOTAL RECONCILIATION")
print("=" * 55)

print("\nTotal web order rows:", len(web))
print("Orders with total mismatches:", len(mismatches))

print("\nMismatch details:")
print(
    mismatches[
        ["order_id", "country_code", "currency",
         "subtotal", "discount", "shipping",
         "order_total", "expected_total", "difference"]
    ].to_string(index=False)
)

print("\nTotal absolute discrepancy:")
print(mismatches["difference"].abs().sum())