
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

df = pd.read_csv(raw / "orders_marketplace.csv")

print("=" * 60)
print("MARKETPLACE ORDER INVESTIGATION")
print("=" * 60)

print("\n1. Dataset shape:")
print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\n2. Missing values:")
print(df.isna().sum())

print("\n3. Order status frequency:")
print(df["OrderStatus"].value_counts(dropna=False))

print("\n4. Normalized order status frequency:")
normalized_status = df["OrderStatus"].astype("string").str.strip().str.lower()
print(normalized_status.value_counts(dropna=False))

print("\n5. Currency frequency:")
print(df["Ccy"].value_counts(dropna=False))

print("\n6. Order date investigation:")
df["OrderDate_parsed"] = pd.to_datetime(
    df["OrderDate"], errors="coerce"
)
print("Unparseable dates:", df["OrderDate_parsed"].isna().sum())
print("Earliest date:", df["OrderDate_parsed"].min())
print("Latest date:", df["OrderDate_parsed"].max())

print("\n7. Extracted timestamp investigation:")
df["ExtractedAt_parsed"] = pd.to_datetime(
    df["ExtractedAt"], errors="coerce"
)
print("Unparseable extraction timestamps:",
      df["ExtractedAt_parsed"].isna().sum())
print("Earliest extraction:", df["ExtractedAt_parsed"].min())
print("Latest extraction:", df["ExtractedAt_parsed"].max())

print("\n8. Currency and country/date combinations:")
print(
    df.groupby(["Ccy", "OrderDate"], dropna=False)
    .size()
    .groupby(level=0)
    .describe()
)

print("\n9. Order amount reconciliation:")
df["expected_net"] = (
    df["GrossAmount"] - df["Discount"] + df["ShippingFee"]
)
df["difference"] = df["NetAmount"] - df["expected_net"]

mismatches = df[df["difference"].abs() > 0.01]
print("Rows with amount mismatch:", len(mismatches))
print(
    mismatches[
        ["OrderNo", "Ccy", "GrossAmount", "Discount",
         "ShippingFee", "NetAmount", "difference"]
    ].to_string(index=False)
)
