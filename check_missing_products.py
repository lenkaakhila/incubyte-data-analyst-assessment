import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

items = pd.read_csv(raw / "order_items.csv")
products = pd.read_csv(raw / "products.csv")

# Standardize SKU formatting
items["product_sku"] = items["product_sku"].astype(str).str.strip()
products["product_sku"] = products["product_sku"].astype(str).str.strip()

# Find SKUs used in order items but missing from products
missing = items[~items["product_sku"].isin(products["product_sku"])]

print("=" * 55)
print("MISSING PRODUCT SKU INVESTIGATION")
print("=" * 55)

print("\nTotal order-item rows:", len(items))
print("Total product catalogue rows:", len(products))
print("Order-item rows with missing product SKUs:", len(missing))

print("\nMissing SKU frequency:")
print(missing["product_sku"].value_counts())

print("\nMissing SKUs by source system:")
print(missing["source_system"].value_counts())

print("\nSample affected rows:")
print(missing.head(10).to_string(index=False))