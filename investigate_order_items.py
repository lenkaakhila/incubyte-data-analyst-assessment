from pathlib import Path
import pandas as pd

# Locate the original dataset
project = Path(__file__).resolve().parent
raw = project / "data" / "raw" / "Brewcraft_data_pack_DC"

# Load order items
items = pd.read_csv(raw / "order_items.csv")

print("=" * 60)
print("ORDER ITEMS - DATA QUALITY INVESTIGATION")
print("=" * 60)

# 1. Missing unit prices
print("\n1. MISSING UNIT PRICES")
print("Missing unit_price rows:", items["unit_price"].isna().sum())

print(items[items["unit_price"].isna()].head(10))

# 2. Quantity validation
print("\n2. QUANTITY VALIDATION")
print("Zero quantities:", (items["quantity"] == 0).sum())
print("Negative quantities:", (items["quantity"] < 0).sum())

# 3. Negative prices and discounts
print("\n3. PRICE AND DISCOUNT VALIDATION")
print("Negative unit prices:", (items["unit_price"] < 0).sum())
print("Negative line discounts:", (items["line_discount"] < 0).sum())

# 4. Missing product SKUs
print("\n4. MISSING PRODUCT SKUS")
print("Missing product SKU values:", items["product_sku"].isna().sum())

print("\nSKU frequency:")
print(items["product_sku"].value_counts(dropna=False).head(15))

# 5. Source-system labels
print("\n5. SOURCE SYSTEM LABELS")
print(items["source_system"].value_counts(dropna=False))

print("\n" + "=" * 60)
print("ORDER ITEM INVESTIGATION COMPLETED")
print("=" * 60)