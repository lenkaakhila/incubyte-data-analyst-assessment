
from pathlib import Path
import pandas as pd

# Locate original files
project_folder = Path(__file__).resolve().parent
raw_folder = (
    project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"
)

print("=" * 65)
print("BREWCRAFT - DUPLICATE INVESTIGATION")
print("=" * 65)

# 1. Investigate website orders
web = pd.read_csv(raw_folder / "orders_web.csv")

print("\n1. WEB ORDERS")
print("Total rows:", len(web))
print("Exact duplicate rows:", web.duplicated().sum())

web_duplicates = web[
    web.duplicated(keep=False)
].sort_values("order_id")

print("\nSample of exact duplicate web records:")
print(web_duplicates.head(10).to_string(index=False))

print("\nRepeated web order IDs:")
print(web["order_id"].value_counts().loc[lambda x: x > 1].head(10))


# 2. Investigate marketplace orders
market = pd.read_csv(raw_folder / "orders_marketplace.csv")

print("\n2. MARKETPLACE ORDERS")
print("Total rows:", len(market))
print("Exact duplicate rows:", market.duplicated().sum())

repeated_market_ids = market[
    market.duplicated("OrderNo", keep=False)
].sort_values(["OrderNo", "ExtractedAt"])

print("\nRepeated marketplace order IDs:")
print("Rows involved:", len(repeated_market_ids))
print(repeated_market_ids.head(20).to_string(index=False))


# 3. Investigate order items
items = pd.read_csv(raw_folder / "order_items.csv")

print("\n3. ORDER ITEMS")
print("Total rows:", len(items))
print("Exact duplicate rows:", items.duplicated().sum())

item_duplicates = items[
    items.duplicated(keep=False)
]

print("\nSample of exact duplicate order-item records:")
print(item_duplicates.head(10).to_string(index=False))

print("\nRepeated line IDs within source system:")
line_counts = items.groupby(
    ["source_system", "line_id"]
).size()

print(line_counts[line_counts > 1].head(20))


# 4. Investigate returns
returns = pd.read_csv(raw_folder / "returns.csv")

print("\n4. RETURNS")
print("Total rows:", len(returns))
print("Exact duplicate rows:", returns.duplicated().sum())

return_duplicates = returns[
    returns.duplicated(keep=False)
]

print("\nSample of exact duplicate return records:")
print(return_duplicates.head(10).to_string(index=False))

print("\nRepeated return IDs:")
return_counts = returns["return_id"].value_counts()
print(return_counts[return_counts > 1].head(20))


print("\n" + "=" * 65)
print("DUPLICATE INVESTIGATION COMPLETED")
print("=" * 65)
