
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

web = pd.read_csv(raw / "orders_web.csv").drop_duplicates()
market = pd.read_csv(raw / "orders_marketplace.csv")
returns = pd.read_csv(raw / "returns.csv").drop_duplicates()

# Keep latest marketplace snapshot
market = market.sort_values("ExtractedAt").drop_duplicates(
    subset=["OrderNo"], keep="last"
)

# Prepare order keys and currencies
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

# Normalize return keys
returns["source_system"] = (
    returns["source_system"].astype(str).str.strip().str.upper()
)
returns["order_id"] = returns["order_id"].astype(str).str.strip()

# Match returns to orders
check = returns.merge(
    orders,
    on=["source_system", "order_id"],
    how="left"
)

# Show all returns without matched order currency
unmatched_currency = check[check["order_currency"].isna()]

print("=" * 60)
print("UNMATCHED RETURN INVESTIGATION")
print("=" * 60)

print("\n1. Returns without order currency:")
print("Count:", len(unmatched_currency))
print(
    unmatched_currency[
        ["return_id", "source_system", "order_id",
         "product_sku", "quantity", "refund_amount",
         "currency", "reason", "order_currency"]
    ].to_string(index=False)
)

print("\n2. Total unmatched refund amounts by currency:")
print(
    unmatched_currency.groupby("currency")["refund_amount"]
    .agg(["count", "sum"])
)

print("\n3. Total unmatched refund amount by source:")
print(
    unmatched_currency.groupby("source_system")["refund_amount"]
    .agg(["count", "sum"])
)
