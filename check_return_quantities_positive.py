
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

items = pd.read_csv(raw / "order_items.csv").drop_duplicates()
returns = pd.read_csv(raw / "returns.csv").drop_duplicates()

def normalize_source(value):
    value = str(value).strip().upper()
    if value == "MARKETPLACE":
        return "MKT"
    return value

for df in [items, returns]:
    df["source_system"] = df["source_system"].apply(normalize_source)
    df["order_id"] = df["order_id"].astype(str).str.strip()
    df["product_sku"] = df["product_sku"].astype(str).str.strip()

# Keep only positive sales quantities
valid_items = items[items["quantity"] > 0].copy()

sold = (
    valid_items.groupby(
        ["source_system", "order_id", "product_sku"],
        as_index=False
    )["quantity"]
    .sum()
    .rename(columns={"quantity": "positive_sold_quantity"})
)

returned = (
    returns.groupby(
        ["source_system", "order_id", "product_sku"],
        as_index=False
    )["quantity"]
    .sum()
    .rename(columns={"quantity": "returned_quantity"})
)

comparison = returned.merge(
    sold,
    on=["source_system", "order_id", "product_sku"],
    how="left"
)

comparison["positive_sold_quantity"] = (
    comparison["positive_sold_quantity"].fillna(0)
)

comparison["quantity_difference"] = (
    comparison["returned_quantity"]
    - comparison["positive_sold_quantity"]
)

over_returned = comparison[
    comparison["returned_quantity"]
    > comparison["positive_sold_quantity"]
]

print("=" * 60)
print("RETURN QUANTITY VS POSITIVE SOLD QUANTITY")
print("=" * 60)

print("\nReturn combinations checked:", len(comparison))
print("Combinations exceeding positive sold quantity:", len(over_returned))

if len(over_returned) > 0:
    print("\nOver-returned combinations:")
    print(over_returned.to_string(index=False))
else:
    print("\nNo over-returned combinations found.")

print("\nTotal positive sold quantity in returned combinations:",
      comparison["positive_sold_quantity"].sum())

print("Total returned quantity:",
      comparison["returned_quantity"].sum())
