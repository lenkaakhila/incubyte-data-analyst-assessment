from pathlib import Path
import pandas as pd

project = Path(__file__).resolve().parent
raw = project / "data" / "raw" / "Brewcraft_data_pack_DC"

items = pd.read_csv(raw / "order_items.csv")

print("=" * 60)
print("INSPECTING INVALID ORDER ITEM RECORDS")
print("=" * 60)

# Standardize source-system labels for investigation
items["source_system_normalized"] = (
    items["source_system"]
    .astype("string")
    .str.strip()
    .str.upper()
    .replace({"MARKETPLACE": "MKT"})
)

# 1. Zero quantities
print("\n1. ZERO QUANTITY RECORDS")
print(items[items["quantity"] == 0].to_string(index=False))

# 2. Negative quantities
print("\n2. NEGATIVE QUANTITY RECORDS")
print(items[items["quantity"] < 0].to_string(index=False))

# 3. Missing unit prices
print("\n3. MISSING UNIT PRICE RECORDS")
print(items[items["unit_price"].isna()].to_string(index=False))

# 4. Check whether the problematic records belong to
#    the same source system and order IDs
print("\n4. INVALID QUANTITY BY SOURCE SYSTEM")
print(
    items[items["quantity"] <= 0]
    .groupby("source_system_normalized")
    .size()
)

print("\n" + "=" * 60)
print("INSPECTION COMPLETED")
print("=" * 60)