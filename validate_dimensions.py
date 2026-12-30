import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("REPORTING DIMENSIONS VALIDATION")
print("=" * 65)

dimensions = {
    "dim_customer": "customer_id",
    "dim_product": "product_sku",
    "dim_date": "calendar_date",
    "dim_region": "region_code"
}

for table, key in dimensions.items():
    print(f"\n{table.upper()}")
    print("-" * 50)

    count = connection.execute(
        f"SELECT COUNT(*) FROM mart.{table}"
    ).fetchone()[0]

    duplicates = connection.execute(
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT {key}
            FROM mart.{table}
            GROUP BY {key}
            HAVING COUNT(*) > 1
        )
        """
    ).fetchone()[0]

    null_keys = connection.execute(
        f"""
        SELECT COUNT(*)
        FROM mart.{table}
        WHERE {key} IS NULL
        """
    ).fetchone()[0]

    print(f"Total rows: {count}")
    print(f"Duplicate keys: {duplicates}")
    print(f"Null keys: {null_keys}")

print("\nDATE DIMENSION RANGE")
print("-" * 50)

print(
    connection.execute(
        """
        SELECT MIN(calendar_date), MAX(calendar_date)
        FROM mart.dim_date
        """
    ).fetchone()
)

print("\nREGION DIMENSION VALUES")
print("-" * 50)

print(
    connection.execute(
        """
        SELECT region_code, region_name
        FROM mart.dim_region
        ORDER BY region_code
        """
    ).fetchall()
)

connection.close()

print("\nValidation completed.")