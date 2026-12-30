
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

returns = pd.read_csv(raw / "returns.csv")

print("=" * 60)
print("RETURNS DATA INVESTIGATION")
print("=" * 60)

print("\n1. Dataset shape:")
print("Rows:", len(returns))

print("\n2. Missing values:")
print(returns.isna().sum())

print("\n3. Source system frequency:")
print(returns["source_system"].value_counts(dropna=False))

print("\n4. Return reason frequency:")
print(returns["reason"].value_counts(dropna=False))

print("\n5. Currency frequency:")
print(returns["currency"].value_counts(dropna=False))

print("\n6. Return date investigation:")
returns["return_date_parsed"] = pd.to_datetime(
    returns["return_date"], errors="coerce"
)
print("Unparseable dates:", returns["return_date_parsed"].isna().sum())
print("Earliest date:", returns["return_date_parsed"].min())
print("Latest date:", returns["return_date_parsed"].max())

print("\n7. Quantity validation:")
print("Zero quantity:", (returns["quantity"] == 0).sum())
print("Negative quantity:", (returns["quantity"] < 0).sum())

print("\n8. Refund amount validation:")
print("Zero refund:", (returns["refund_amount"] == 0).sum())
print("Negative refund:", (returns["refund_amount"] < 0).sum())
print("Missing refund:", returns["refund_amount"].isna().sum())

print("\n9. Refund statistics by currency:")
print(
    returns.groupby("currency")["refund_amount"]
    .agg(["count", "sum", "min", "max", "mean"])
)

print("\n10. Duplicate return IDs:")
duplicate_ids = returns[
    returns.duplicated(subset=["return_id"], keep=False)
].sort_values("return_id")

print("Rows involved:", len(duplicate_ids))
print(duplicate_ids.to_string(index=False))
