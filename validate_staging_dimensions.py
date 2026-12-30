
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("STAGING DIMENSIONS VALIDATION")
print("=" * 65)

# CUSTOMER VALIDATION
print("\nCUSTOMER VALIDATION")
print("-" * 65)

customer_count = connection.execute("""
    SELECT COUNT(*) FROM stg.customers
""").fetchone()[0]

print(f"Total staged customers: {customer_count:,}")

print("\nCustomer quality status:")

customer_quality = connection.execute("""
    SELECT customer_quality_status, COUNT(*) AS row_count
    FROM stg.customers
    GROUP BY customer_quality_status
    ORDER BY customer_quality_status
""").df()

print(customer_quality.to_string(index=False))

customer_duplicates = connection.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT customer_id
        FROM stg.customers
        GROUP BY customer_id
        HAVING COUNT(*) > 1
    )
""").fetchone()[0]

print(f"\nDuplicate customer IDs: {customer_duplicates:,}")

# PRODUCT VALIDATION
print("\nPRODUCT VALIDATION")
print("-" * 65)

product_count = connection.execute("""
    SELECT COUNT(*) FROM stg.products
""").fetchone()[0]

print(f"Total staged products: {product_count:,}")

print("\nProduct categories:")

categories = connection.execute("""
    SELECT category, COUNT(*) AS product_count
    FROM stg.products
    GROUP BY category
    ORDER BY category
""").df()

print(categories.to_string(index=False))

print("\nProduct quality status:")

product_quality = connection.execute("""
    SELECT product_quality_status, COUNT(*) AS row_count
    FROM stg.products
    GROUP BY product_quality_status
    ORDER BY product_quality_status
""").df()

print(product_quality.to_string(index=False))

product_duplicates = connection.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT product_sku
        FROM stg.products
        GROUP BY product_sku
        HAVING COUNT(*) > 1
    )
""").fetchone()[0]

print(f"\nDuplicate product SKUs: {product_duplicates:,}")

print("\nVALIDATION COMPLETED")
print("=" * 65)

connection.close()
