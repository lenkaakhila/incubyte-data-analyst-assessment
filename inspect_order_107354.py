
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

orders = pd.read_csv(raw / "orders_web.csv")
items = pd.read_csv(raw / "order_items.csv")
returns = pd.read_csv(raw / "returns.csv")

order_id = "107354"

order = orders[
    orders["order_id"].astype(str).str.strip() == order_id
]

item_rows = items[
    (items["source_system"].astype(str).str.strip().str.upper() == "WEB")
    & (items["order_id"].astype(str).str.strip() == order_id)
]

return_rows = returns[
    (returns["source_system"].astype(str).str.strip().str.upper() == "WEB")
    & (returns["order_id"].astype(str).str.strip() == order_id)
]

print("=" * 60)
print("ORDER 107354 INVESTIGATION")
print("=" * 60)

print("\n1. Original order:")
print(order.to_string(index=False))

print("\n2. Order item lines:")
print(item_rows.to_string(index=False))

print("\n3. Linked return records:")
print(return_rows.to_string(index=False))

print("\n4. Order item totals:")
if not item_rows.empty:
    item_rows = item_rows.copy()
    item_rows["line_gross"] = (
        item_rows["quantity"] * item_rows["unit_price"]
    )
    item_rows["line_net"] = (
        item_rows["line_gross"] - item_rows["line_discount"]
    )
    print(item_rows[["quantity", "unit_price",
                     "line_discount", "line_net"]].to_string(index=False))
    print("Total line net:", item_rows["line_net"].sum())
