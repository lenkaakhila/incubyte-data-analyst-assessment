
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("COMPOSITE ORDER KEY VALIDATION")
print("=" * 65)

for table in ["fact_sales", "fact_refunds"]:

    print(f"\n{table.upper()}")
    print("-" * 50)

    result = connection.execute(
        f"""
        SELECT
            COUNT(*) AS total_rows,
            COUNT(order_key) AS populated_keys,
            COUNT(DISTINCT order_key) AS distinct_orders,
            COUNT(*) FILTER (
                WHERE order_key IS NULL
            ) AS missing_keys
        FROM mart.{table}
        """
    ).fetchone()

    print(f"Total rows: {result[0]}")
    print(f"Populated keys: {result[1]}")
    print(f"Distinct orders: {result[2]}")
    print(f"Missing keys: {result[3]}")

    samples = connection.execute(
        f"""
        SELECT DISTINCT order_key
        FROM mart.{table}
        ORDER BY order_key
        LIMIT 5
        """
    ).fetchall()

    print("Sample keys:", samples)

connection.close()
print("\nValidation completed.")
