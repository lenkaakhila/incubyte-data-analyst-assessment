
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"
output_folder = project_folder / "powerbi_data"

output_folder.mkdir(parents=True, exist_ok=True)

tables = [
    "fact_sales",
    "fact_refunds",
    "dim_customer",
    "dim_product",
    "dim_date",
    "dim_region"
]

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("POWER BI DATA EXPORT")
print("=" * 65)

for table in tables:

    output_path = output_folder / f"{table}.csv"

    connection.execute(
        f"""
        COPY (
            SELECT *
            FROM mart.{table}
        )
        TO '{output_path.as_posix()}'
        (HEADER, DELIMITER ',');
        """
    )

    row_count = connection.execute(
        f"SELECT COUNT(*) FROM mart.{table}"
    ).fetchone()[0]

    file_size = output_path.stat().st_size

    print(f"\nTable: {table}")
    print(f"Rows exported: {row_count}")
    print(f"File: {output_path}")
    print(f"File size: {file_size:,} bytes")

connection.close()

print("\n" + "=" * 65)
print("ALL TABLES EXPORTED SUCCESSFULLY")
print("=" * 65)
