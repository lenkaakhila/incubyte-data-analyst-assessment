
from pathlib import Path
import pandas as pd

project = Path(__file__).resolve().parent
raw = project / "data" / "raw" / "Brewcraft_data_pack_DC"

# Load source files
items = pd.read_csv(raw / "order_items.csv")
web = pd.read_csv(raw / "orders_web.csv")
marketplace = pd.read_csv(raw / "orders_marketplace.csv")
returns = pd.read_csv(raw / "returns.csv")
returns = returns.drop_duplicates()

def normalize_source(series):
    return (
        series.astype("string")
        .str.strip()
        .str.upper()
        .replace({"MARKETPLACE": "MKT"})
    )

# Normalize source labels
items["source_system"] = normalize_source(items["source_system"])
returns["source_system"] = normalize_source(returns["source_system"])

# Prepare web order lookup
web_orders = web[["order_id", "status"]].copy()
web_orders["source_system"] = "WEB"
web_orders = web_orders.rename(columns={"order_id": "order_id", "status": "order_status"})

# Prepare marketplace order lookup
market_orders = marketplace[["OrderNo", "OrderStatus"]].copy()
market_orders["source_system"] = "MKT"
market_orders = market_orders.rename(
    columns={"OrderNo": "order_id", "OrderStatus": "order_status"}
)

# Combine both order systems
orders = pd.concat([web_orders, market_orders], ignore_index=True)

# Remove repeated web orders and keep latest marketplace snapshot
orders = orders.drop_duplicates(
    subset=["source_system", "order_id"],
    keep="last"
)

# Summarize returns by source, order and product
return_summary = (
    returns.groupby(
        ["source_system", "order_id", "product_sku"],
        as_index=False
    )
    .agg(
        return_records=("return_id", "nunique"),
        returned_quantity=("quantity", "sum"),
        refund_amount=("refund_amount", "sum"),
        return_reasons=("reason", lambda x: ", ".join(sorted(set(x))))
    )
)

# Select zero and negative quantity lines
invalid = items[items["quantity"] <= 0].copy()

# Attach order status
result = invalid.merge(
    orders,
    on=["source_system", "order_id"],
    how="left"
)

# Attach matching return information
result = result.merge(
    return_summary,
    on=["source_system", "order_id", "product_sku"],
    how="left"
)

print("=" * 70)
print("INVALID ORDER LINES - ORDER AND RETURN VALIDATION")
print("=" * 70)

print("\nTotal invalid quantity lines:", len(result))
print("Lines without matching order:", result["order_status"].isna().sum())
print("Lines with matching return:", result["return_records"].notna().sum())

print("\nFULL INVESTIGATION RESULTS")
columns = [
    "line_id",
    "source_system",
    "order_id",
    "product_sku",
    "quantity",
    "unit_price",
    "order_status",
    "return_records",
    "returned_quantity",
    "refund_amount",
    "return_reasons"
]

print(result[columns].fillna("No matching record").to_string(index=False))

print("\n" + "=" * 70)
print("VALIDATION COMPLETED")
print("=" * 70)
