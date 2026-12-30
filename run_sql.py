
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

sql_file = project_folder / "sql" / "09_add_order_keys.sql"
connection = duckdb.connect(str(database_path))

try:
    sql_code = sql_file.read_text(encoding="utf-8")
    connection.execute(sql_code)

    print("SQL script executed successfully!")
    print(f"Executed: {sql_file.name}")

except Exception as error:
    print("SQL execution failed.")
    print(error)

finally:
    connection.close()
