import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

tables = [
    "fact_sales",
    "fact_refunds",
    "dim_customer",
    "dim_product",
    "dim_date",
    "dim_region"
]

print("=" * 70)
print("REPORTING MODEL STRUCTURE")
print("=" * 70)

for table in tables:
    print(f"\nMART.{table.upper()}")
    print("-" * 60)

    columns = connection.execute(
        """
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'mart'
          AND table_name = ?
        ORDER BY ordinal_position
        """,
        [table]
    ).fetchall()

    for column_name, data_type in columns:
        print(f"{column_name:<40} {data_type}")

connection.close()
print("\nInspection completed.")