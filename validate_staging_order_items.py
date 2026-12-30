
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("STAGING ORDER ITEMS VALIDATION")
print("=" * 65)

count = connection.execute("""
    SELECT COUNT(*) FROM stg.order_items
""").fetchone()[0]

print(f"\nTotal staging order-item rows: {count:,}")

print("\nSOURCE SYSTEM COUNTS")
print("-" * 65)

source_counts = connection.execute("""
    SELECT source_system, COUNT(*) AS row_count
    FROM stg.order_items
    GROUP BY source_system
    ORDER BY source_system
""").df()

print(source_counts.to_string(index=False))

print("\nLINE QUALITY STATUS")
print("-" * 65)

quality_counts = connection.execute("""
    SELECT line_quality_status, COUNT(*) AS row_count
    FROM stg.order_items
    GROUP BY line_quality_status
    ORDER BY line_quality_status
""").df()

print(quality_counts.to_string(index=False))

print("\nDUPLICATE LINE KEY CHECK")
print("-" * 65)

duplicates = connection.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT source_system, line_id
        FROM stg.order_items
        GROUP BY source_system, line_id
        HAVING COUNT(*) > 1
    )
""").fetchone()[0]

print(f"Duplicate source-system + line-ID combinations: {duplicates:,}")

print("\nSALES AMOUNT CHECK")
print("-" * 65)

amounts = connection.execute("""
    SELECT
        COUNT(line_net_amount) AS calculated_lines,
        SUM(line_net_amount) AS total_line_net_amount
    FROM stg.order_items
""").fetchone()

print(f"Lines with calculated amounts: {amounts[0]:,}")
print(f"Total line net amount (mixed currencies): {amounts[1]}")

print("\nSAMPLE STAGING RECORDS")
print("-" * 65)

sample = connection.execute("""
    SELECT *
    FROM stg.order_items
    LIMIT 10
""").df()

print(sample.to_string(index=False))

print("\nVALIDATION COMPLETED")
print("=" * 65)

connection.close()
