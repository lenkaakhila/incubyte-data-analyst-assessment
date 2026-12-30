import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

tables = connection.execute("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'stg'
    ORDER BY table_name
""").fetchall()

print("STAGING TABLES")
print("=" * 40)

for index, table in enumerate(tables, start=1):
    print(f"{index}. {table[0]}")

print("=" * 40)
print(f"Total staging tables: {len(tables)}")

connection.close()