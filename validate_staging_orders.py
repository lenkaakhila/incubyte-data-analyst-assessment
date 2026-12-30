
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("STAGING ORDERS VALIDATION")
print("=" * 65)

for table in ["orders_web", "orders_marketplace", "orders"]:
    count = connection.execute(
        f"SELECT COUNT(*) FROM stg.{table}"
    ).fetchone()[0]

    print(f"\n{table}: {count:,} rows")

print("\nORDER STATUS COUNTS")
print("-" * 65)

status_counts = connection.execute("""
    SELECT source_system, order_status, COUNT(*) AS order_count
    FROM stg.orders
    GROUP BY source_system, order_status
    ORDER BY source_system, order_status
""").df()

print(status_counts.to_string(index=False))

print("\nDATA QUALITY CHECKS")
print("-" * 65)

checks = {
    "Missing order IDs": """
        SELECT COUNT(*) FROM stg.orders
        WHERE order_id IS NULL OR TRIM(order_id) = ''
    """,
    "Missing reporting dates": """
        SELECT COUNT(*) FROM stg.orders
        WHERE order_date_ist IS NULL
    """,
    "Missing currencies": """
        SELECT COUNT(*) FROM stg.orders
        WHERE currency IS NULL OR TRIM(currency) = ''
    """,
    "Duplicate source-order keys": """
        SELECT COUNT(*) FROM (
            SELECT source_system, order_id
            FROM stg.orders
            GROUP BY source_system, order_id
            HAVING COUNT(*) > 1
        )
    """
}

for label, query in checks.items():
    result = connection.execute(query).fetchone()[0]
    print(f"{label}: {result:,}")

print("\nSAMPLE COMBINED ORDERS")
print("-" * 65)

sample = connection.execute("""
    SELECT source_system, order_id, order_date_ist,
           country_code, currency, order_status, order_total
    FROM stg.orders
    ORDER BY source_system, order_id
    LIMIT 10
""").df()

print(sample.to_string(index=False))

print("\nVALIDATION COMPLETED")
print("=" * 65)

connection.close()
