
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

tables = [
    "orders_web",
    "orders_marketplace",
    "order_items",
    "returns",
    "customers",
    "products",
    "fx_rates"
]

print("=" * 65)
print("BREWCRAFT RAW DATABASE STRUCTURE")
print("=" * 65)

for table in tables:

    print(f"\nTABLE: raw.{table}")
    print("-" * 65)

    columns = connection.execute(f"""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'raw'
          AND table_name = '{table}'
        ORDER BY ordinal_position
    """).fetchall()

    print("Columns:")
    for column_name, data_type in columns:
        print(f"  {column_name}: {data_type}")

    count = connection.execute(
        f"SELECT COUNT(*) FROM raw.{table}"
    ).fetchone()[0]

    print(f"\nRow count: {count}")

    print("\nSample records:")
    sample = connection.execute(
        f"SELECT * FROM raw.{table} LIMIT 3"
    ).df()

    print(sample.to_string(index=False))

print("\n" + "=" * 65)
print("RAW DATABASE INSPECTION COMPLETED")
print("=" * 65)

connection.close()
