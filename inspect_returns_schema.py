
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("STAGING RETURNS TABLE COLUMNS")
print("=" * 50)

print(connection.execute("""
    DESCRIBE stg.returns
""").fetchdf().to_string(index=False))

print("\nSAMPLE RETURNS")
print("=" * 50)

print(connection.execute("""
    SELECT *
    FROM stg.returns
    LIMIT 3
""").fetchdf().to_string(index=False))

connection.close()
