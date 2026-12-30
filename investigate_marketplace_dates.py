
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

df = pd.read_csv(raw / "orders_marketplace.csv")

print("=" * 60)
print("MARKETPLACE DATE FORMAT INVESTIGATION")
print("=" * 60)

print("\n1. Original date examples:")
print(df["OrderDate"].head(20).to_string(index=False))

print("\n2. Original date format frequency:")
print(df["OrderDate"].astype(str).str.extract(
    r"^(\d{1,2}[-/]\d{1,2}[-/]\d{4})$"
)[0].value_counts().head(20))

print("\n3. Parse using day-first format:")
parsed = pd.to_datetime(
    df["OrderDate"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
)

print("Unparseable dates:", parsed.isna().sum())
print("Earliest date:", parsed.min())
print("Latest date:", parsed.max())

print("\n4. Remaining unparseable original values:")
print(
    df.loc[parsed.isna(), ["OrderNo", "OrderDate"]]
    .to_string(index=False)
)

print("\n5. Parsed date year frequency:")
print(parsed.dt.year.value_counts(dropna=False).sort_index())

print("\n6. Parsed date month frequency:")
print(parsed.dt.month.value_counts(dropna=False).sort_index())
