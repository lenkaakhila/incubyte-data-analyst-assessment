import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

tables = [
    "stg.orders",
    "stg.order_items",
    "stg.fx_rates"
]

for table in tables:
    print("\n" + "=" * 60)
    print(f"TABLE: {table}")
    print("=" * 60)

    result = connection.execute(
        f"DESCRIBE SELECT * FROM {table}"
    ).fetchdf()

    print(result[["column_name", "column_type"]].to_string(index=False))

connection.close()