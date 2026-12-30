
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("ORDER ITEM TO ORDER LINK VALIDATION")
print("=" * 65)

result = connection.execute("""
    SELECT
        COUNT(*) AS total_lines,
        COUNT(o.order_id) AS matched_lines,
        COUNT(*) - COUNT(o.order_id) AS unmatched_lines
    FROM stg.order_items i
    LEFT JOIN stg.orders o
        ON i.source_system = o.source_system
       AND i.order_id = o.order_id
""").fetchone()

print(f"\nTotal order-item lines: {result[0]:,}")
print(f"Matched to orders: {result[1]:,}")
print(f"Unmatched to orders: {result[2]:,}")

print("\nUNMATCHED SOURCE AND ORDER IDS")
print("-" * 65)

unmatched = connection.execute("""
    SELECT
        i.source_system,
        i.order_id,
        COUNT(*) AS line_count
    FROM stg.order_items i
    LEFT JOIN stg.orders o
        ON i.source_system = o.source_system
       AND i.order_id = o.order_id
    WHERE o.order_id IS NULL
    GROUP BY i.source_system, i.order_id
    ORDER BY i.source_system, i.order_id
""").df()

if unmatched.empty:
    print("No unmatched order-item records.")
else:
    print(unmatched.to_string(index=False))

print("\nVALIDATION COMPLETED")
print("=" * 65)

connection.close()
