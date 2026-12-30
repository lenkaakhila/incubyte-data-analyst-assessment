import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

products = pd.read_csv(raw / "products.csv")

print("=" * 55)
print("PRODUCT CATALOGUE INVESTIGATION")
print("=" * 55)

print("\n1. Product catalogue:")
print(products.to_string(index=False))

print("\n2. Duplicate product SKUs:")
print(products[products.duplicated("product_sku", keep=False)]
      .sort_values(["product_sku", "updated_at"])
      .to_string(index=False))

print("\n3. Category frequency:")
print(products["category"].value_counts(dropna=False))

print("\n4. Missing values:")
print(products.isnull().sum())

print("\n5. Product SKU counts:")
print("Total rows:", len(products))
print("Unique SKUs:", products["product_sku"].nunique())