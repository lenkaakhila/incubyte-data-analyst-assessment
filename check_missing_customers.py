import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

# Load source files
web = pd.read_csv(raw / "orders_web.csv")
marketplace = pd.read_csv(raw / "orders_marketplace.csv")
customers = pd.read_csv(raw / "customers.csv")

# Standardize column names
web = web.rename(columns={
    "order_id": "order_id",
    "customer_id": "customer_id"
})

marketplace = marketplace.rename(columns={
    "OrderNo": "order_id",
    "CustomerRef": "customer_id"
})

# Keep latest marketplace snapshot
marketplace["ExtractedAt"] = pd.to_datetime(
    marketplace["ExtractedAt"], errors="coerce"
)
marketplace = marketplace.sort_values("ExtractedAt")
marketplace = marketplace.drop_duplicates(
    subset=["order_id"], keep="last"
)

# Combine order sources
orders = pd.concat([
    web[["order_id", "customer_id"]].assign(source_system="WEB"),
    marketplace[["order_id", "customer_id"]].assign(source_system="MKT")
], ignore_index=True)

# Compare customer references with customer master
customer_ids = customers["customer_id"].astype(str).str.strip()
orders["customer_id"] = orders["customer_id"].astype(str).str.strip()

missing = orders[~orders["customer_id"].isin(customer_ids)]

print("=" * 55)
print("MISSING CUSTOMER INVESTIGATION")
print("=" * 55)

print("\nTotal combined orders:", len(orders))
print("Unique customer records:", customers["customer_id"].nunique())
print("Orders referencing missing customers:", len(missing))

print("\nMissing customer references by source:")
print(missing["source_system"].value_counts())

print("\nMissing customer IDs:")
print(missing["customer_id"].value_counts())

print("\nSample affected orders:")
print(missing.head(20).to_string(index=False))