import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

relationships = [
    ("fact_sales", "customer_id", "dim_customer", "customer_id"),
    ("fact_sales", "product_sku", "dim_product", "product_sku"),
    ("fact_sales", "order_date_ist", "dim_date", "calendar_date"),
    ("fact_sales", "region", "dim_region", "region_code"),

    ("fact_refunds", "customer_id", "dim_customer", "customer_id"),
    ("fact_refunds", "product_sku", "dim_product", "product_sku"),
    ("fact_refunds", "return_date", "dim_date", "calendar_date"),
    ("fact_refunds", "region", "dim_region", "region_code"),
]

print("=" * 75)
print("FACT-TO-DIMENSION RELATIONSHIP VALIDATION")
print("=" * 75)

all_passed = True

for fact, fact_column, dimension, dimension_column in relationships:

    query = f"""
        SELECT COUNT(*)
        FROM mart.{fact} f
        LEFT JOIN mart.{dimension} d
          ON f.{fact_column} = d.{dimension_column}
        WHERE f.{fact_column} IS NULL
           OR d.{dimension_column} IS NULL
    """

    unmatched = connection.execute(query).fetchone()[0]

    total = connection.execute(
        f"SELECT COUNT(*) FROM mart.{fact}"
    ).fetchone()[0]

    status = "PASS" if unmatched == 0 else "CHECK"
    if unmatched > 0:
        all_passed = False

    print(f"\n{fact} -> {dimension}")
    print(f"Join: {fact_column} -> {dimension_column}")
    print(f"Fact rows: {total}")
    print(f"Unmatched rows: {unmatched}")
    print(f"Status: {status}")

print("\n" + "=" * 75)
print("OVERALL RESULT:", "PASS" if all_passed else "CHECK REQUIRED")
print("=" * 75)

connection.close()