
from pathlib import Path
import pandas as pd

project = Path(__file__).resolve().parent
raw = project / "data" / "raw" / "Brewcraft_data_pack_DC"

# Load source files
web = pd.read_csv(raw / "orders_web.csv")
market = pd.read_csv(raw / "orders_marketplace.csv")
items = pd.read_csv(raw / "order_items.csv")
returns = pd.read_csv(raw / "returns.csv")

print("=" * 60)
print("DUPLICATE PATTERN VALIDATION")
print("=" * 60)

# 1. Web order validation
print("\n1. WEB ORDER VALIDATION")

web_counts = web.groupby("order_id").size()
repeated_web_ids = web_counts[web_counts > 1]

print("Repeated order IDs:", len(repeated_web_ids))
print("Rows belonging to repeated IDs:", repeated_web_ids.sum())
print("Maximum rows per order ID:", repeated_web_ids.max())

web_versions = web.drop_duplicates()
conflicting_web_ids = (
    web_versions.groupby("order_id").size()
)
conflicting_web_ids = conflicting_web_ids[
    conflicting_web_ids > 1
]

print("Order IDs with different versions:", len(conflicting_web_ids))


# 2. Marketplace snapshot validation
print("\n2. MARKETPLACE SNAPSHOT VALIDATION")

market_counts = market.groupby("OrderNo").size()
repeated_market_ids = market_counts[market_counts > 1]

print("Repeated order IDs:", len(repeated_market_ids))
print("Rows involved:", repeated_market_ids.sum())
print("Maximum rows per order:", repeated_market_ids.max())

repeated_market = market[
    market["OrderNo"].isin(repeated_market_ids.index)
].copy()

repeated_market["ExtractedAt"] = pd.to_datetime(
    repeated_market["ExtractedAt"],
    errors="coerce"
)

business_columns = [
    "CustomerRef", "OrderDate", "Ccy",
    "GrossAmount", "Discount", "ShippingFee", "NetAmount"
]

business_versions = repeated_market.drop_duplicates(
    subset=["OrderNo"] + business_columns
)

inconsistent_market_ids = (
    business_versions.groupby("OrderNo").size()
)
inconsistent_market_ids = inconsistent_market_ids[
    inconsistent_market_ids > 1
]

print("Repeated IDs with conflicting business details:",
      len(inconsistent_market_ids))

print("\nSnapshot status combinations:")
print(
    repeated_market.groupby("OrderNo")["OrderStatus"]
    .agg(lambda x: " | ".join(sorted(set(x.astype(str)))))
    .value_counts()
)

print("\nLatest snapshot status counts:")
latest_market = (
    repeated_market.sort_values("ExtractedAt")
    .drop_duplicates("OrderNo", keep="last")
)
print(latest_market["OrderStatus"].value_counts(dropna=False))


# 3. Order-item key validation
print("\n3. ORDER ITEM KEY VALIDATION")

items["source_system_normalized"] = (
    items["source_system"].astype("string").str.strip().str.upper()
)

item_key_counts = items.groupby(
    ["source_system_normalized", "line_id"]
).size()

repeated_item_keys = item_key_counts[item_key_counts > 1]

print("Repeated composite line keys:", len(repeated_item_keys))
print("Rows belonging to repeated keys:", repeated_item_keys.sum())

print("\nRepeated source-system labels:")
print(items["source_system"].value_counts(dropna=False))


# 4. Return ID validation
print("\n4. RETURN ID VALIDATION")

return_counts = returns.groupby("return_id").size()
repeated_return_ids = return_counts[return_counts > 1]

print("Repeated return IDs:", len(repeated_return_ids))
print("Rows belonging to repeated return IDs:",
      repeated_return_ids.sum())

return_versions = returns.drop_duplicates()

conflicting_returns = return_versions.groupby("return_id").size()
conflicting_returns = conflicting_returns[conflicting_returns > 1]

print("Return IDs with different record details:",
      len(conflicting_returns))

print("\n" + "=" * 60)
print("VALIDATION COMPLETED")
print("=" * 60)
