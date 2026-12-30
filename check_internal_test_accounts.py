import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("CUSTOMER RECORDS WITH POSSIBLE TEST INDICATORS")
print("=" * 65)

query = """
    SELECT customer_id, full_name, email, country
    FROM stg.customers
    WHERE LOWER(COALESCE(full_name, '')) LIKE '%test%'
       OR LOWER(COALESCE(email, '')) LIKE '%test%'
       OR LOWER(COALESCE(email, '')) LIKE '%internal%'
       OR LOWER(COALESCE(full_name, '')) LIKE '%internal%'
    ORDER BY customer_id
"""

result = connection.execute(query).fetchdf()

print(result.to_string(index=False))
print(f"\nMatching customer records: {len(result)}")

connection.close()