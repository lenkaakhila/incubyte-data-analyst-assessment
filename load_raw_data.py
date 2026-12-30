
import duckdb
from pathlib import Path

# Project paths
project_folder = Path(__file__).parent
raw_folder = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"
database_folder = project_folder / "database"

database_folder.mkdir(exist_ok=True)

database_path = database_folder / "brewcraft.duckdb"

# Connect to DuckDB
connection = duckdb.connect(str(database_path))

# Create raw schema
connection.execute("CREATE SCHEMA IF NOT EXISTS raw")

# Source CSV files and corresponding table names
files = {
    "orders_web": "orders_web.csv",
    "orders_marketplace": "orders_marketplace.csv",
    "order_items": "order_items.csv",
    "returns": "returns.csv",
    "customers": "customers.csv",
    "products": "products.csv",
    "fx_rates": "fx_rates.csv"
}

print("=" * 60)
print("BREWCRAFT RAW DATA LOADING")
print("=" * 60)

for table_name, file_name in files.items():

    file_path = raw_folder / file_name

    if not file_path.exists():
        raise FileNotFoundError(f"Source file not found: {file_path}")

    # Use forward slashes and escape SQL string quotes
    csv_path = file_path.resolve().as_posix().replace("'", "''")

    # Load source data without applying cleaning or transformations
    sql = f"""
        CREATE OR REPLACE TABLE raw.{table_name} AS
        SELECT *
        FROM read_csv(
            '{csv_path}',
            header = true,
            all_varchar = true
        )
    """

    connection.execute(sql)

    row_count = connection.execute(
        f"SELECT COUNT(*) FROM raw.{table_name}"
    ).fetchone()[0]

    print(f"{file_name}: {row_count:,} rows loaded")

print("\n" + "=" * 60)
print("RAW DATA LOADING COMPLETED")
print("=" * 60)

print("\nDatabase location:")
print(database_path)

print("\nRaw tables created:")
for table_name in files:
    print(f"raw.{table_name}")

connection.close()
