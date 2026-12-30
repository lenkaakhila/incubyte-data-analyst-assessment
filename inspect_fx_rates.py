import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

fx = pd.read_csv(raw / "fx_rates.csv")

fx["rate_date"] = pd.to_datetime(fx["rate_date"], errors="coerce")
fx["published_at"] = pd.to_datetime(
    fx["published_at"], errors="coerce"
)

print("=" * 55)
print("TREASURY FX RATE INVESTIGATION")
print("=" * 55)

print("\n1. Currency pair frequency:")
print(fx.groupby(["from_currency", "to_currency"]).size())

print("\n2. Rate statistics:")
print(
    fx.groupby(["from_currency", "to_currency"])["rate"]
    .agg(["count", "min", "max", "mean"])
)

print("\n3. Non-positive rates:")
invalid = fx[fx["rate"] <= 0]
print("Count:", len(invalid))
print(invalid.to_string(index=False))

print("\n4. Suspiciously small rates (below 0.1):")
small = fx[fx["rate"] < 0.1]
print("Count:", len(small))
print(small.to_string(index=False))

print("\n5. Duplicate currency/date keys:")
duplicate_mask = fx.duplicated(
    subset=["rate_date", "from_currency", "to_currency"],
    keep=False
)
duplicates = fx[duplicate_mask].sort_values(
    ["from_currency", "rate_date", "published_at"]
)

print("Rows involved:", len(duplicates))
print(duplicates.to_string(index=False))

print("\n6. Missing values:")
print(fx.isna().sum())