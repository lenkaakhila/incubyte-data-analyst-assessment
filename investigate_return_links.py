
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

# Read source files
web = pd.read_csv(raw / "orders_web.csv")
market = pd.read_csv(raw / "orders_marketplace.csv")
items = pd.read_csv(raw / "order_items.csv")
returns = pd.read_csv(raw / "returns.csv")

# Normalize source labels
def normalize_source(value):
    value = str(value).strip().upper()
    if value == "WEB":
        return "WEB"
    if value in ["MKT", "MARKETPLACE"]:
        return "MKT"
    return value

# Remove exact duplicates from investigation copies
web = web.drop_duplicates()
market = market.sort_values("ExtractedAt").drop_duplicates(
    subset=["OrderNo"], keep="last"
)
items = items.drop_duplicates()
returns = returns.drop_duplicates()

# Prepare order records
web_orders = pd.DataFrame({
    "source_system": "WEB",
    "order_id": web["order_id"].astype(str).str.strip(),
    "order_currency": web["currency"]
})

market_orders = pd.DataFrame({
    "source_system": "MKT",
    "order_id": market["OrderNo"].astype(str).str.strip(),
    "order_currency": market["Ccy"]
})

orders = pd.concat([web_orders, market_orders], ignore_index=True)

# Normalize item and return records
items["source_system"] = items["source_system"].apply(normalize_source)
returns["source_system"] = returns["source_system"].apply(normalize_source)

items["order_id"] = items["order_id"].astype(str).str.strip()
returns["order_id"] = returns["order_id"].astype(str).str.strip()

items["product_sku"] = items["product_sku"].astype(str).str.strip()
returns["product_sku"] = returns["product_sku"].astype(str).str.strip()

# Build composite keys
order_keys = set(zip(orders["source_system"], orders["order_id"]))

item_keys = set(zip(
    items["source_system"],
    items["order_id"],
    items["product_sku"]
))

return_order_keys = list(zip(
    returns["source_system"],
    returns["order_id"]
))

return_item_keys = list(zip(
    returns["source_system"],
    returns["order_id"],
    returns["product_sku"]
))

# Find unmatched records
missing_orders = [
    key for key in return_order_keys if key not in order_keys
]

missing_items = [
    key for key in return_item_keys if key not in item_keys
]

# Match return records to order currencies
check = returns.merge(
    orders,
    on=["source_system", "order_id"],
    how="left"
)

currency_mismatch = check[
    check["order_currency"].notna()
    & (check["currency"] != check["order_currency"])
]

print("=" * 60)
print("RETURN TO ORDER AND PRODUCT LINK INVESTIGATION")
print("=" * 60)

print("\n1. Returns after exact duplicate removal:")
print("Rows:", len(returns))
print("Distinct return IDs:", returns["return_id"].nunique())

print("\n2. Returns without matching orders:")
print("Count:", len(missing_orders))
print(missing_orders[:20])

print("\n3. Returns without matching order-item SKU:")
print("Count:", len(missing_items))
print(missing_items[:20])

print("\n4. Return currency frequency:")
print(returns["currency"].value_counts())

print("\n5. Returns without matched order currency:")
print(check["order_currency"].isna().sum())

print("\n6. Return/order currency mismatches:")
print("Count:", len(currency_mismatch))
print(
    currency_mismatch[
        ["return_id", "source_system", "order_id",
         "currency", "order_currency"]
    ].to_string(index=False)
)

