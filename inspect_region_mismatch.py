import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("REGION VALUE INVESTIGATION")
print("=" * 65)

for table in ["fact_sales", "fact_refunds"]:
    print(f"\n{table.upper()}")
    print("-" * 50)

    results = connection.execute(
        f"""
        SELECT region, COUNT(*) AS records
        FROM mart.{table}
        GROUP BY region
        ORDER BY region
        """
    ).fetchall()

    for row in results:
        print(row)

print("\nDIMENSION REGION VALUES")
print("-" * 50)

results = connection.execute(
    """
    SELECT region_code, region_name
    FROM mart.dim_region
    ORDER BY region_code
    """
).fetchall()

for row in results:
    print(row)

connection.close()