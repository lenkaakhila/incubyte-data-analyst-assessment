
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

# Aggregate sold quantity by source, order and SKU
sold = (
    items.groupby(
        ["source_system", "order_id", "product_sku"],
        as_index=False
    )["quantity"]
    .sum()
    .rename(columns={"quantity": "sold_quantity"})
)

# Aggregate returned quantity by the same grain
returned = (
    returns.groupby(
        ["source_system", "order_id", "product_sku"],
        as_index=False
    )["quantity"]
    .sum()
    .rename(columns={"quantity": "returned_quantity"})
)

# Compare quantities
comparison = returned.merge(
    sold,
    on=["source_system", "order_id", "product_sku"],
    how="left"
)

comparison["sold_quantity"] = comparison["sold_quantity"].fillna(0)
comparison["quantity_difference"] = (
    comparison["returned_quantity"] - comparison["sold_quantity"]
)

over_returned = comparison[
    comparison["returned_quantity"] > comparison["sold_quantity"]
]

print("=" * 60)
print("RETURNED QUANTITY VS SOLD QUANTITY")
print("=" * 60)

print("\n1. Return quantity comparisons:")
print("Unique returned order-product combinations:", len(comparison))

print("\n2. Returned quantities exceeding sold quantities:")
print("Count:", len(over_returned))
print(over_returned.to_string(index=False))

print("\n3. Total quantity comparison:")
print("Total sold quantity in matched return combinations:",
      comparison["sold_quantity"].sum())
print("Total returned quantity:", comparison["returned_quantity"].sum())

print("\n4. Returns with no matching sold quantity:")
no_sale = comparison[comparison["sold_quantity"] == 0]
print("Count:", len(no_sale))
print(no_sale.to_string(index=False))
