import duckdb
from pathlib import Path

database_path = Path(__file__).parent / "database" / "brewcraft.duckdb"
connection = duckdb.connect(str(database_path), read_only=True)

result = connection.execute("""
    SELECT
        customer_id,
        full_name,
        email,
        customer_quality_status
    FROM stg.customers
    WHERE LOWER(COALESCE(full_name, '')) LIKE '%test%'
       OR LOWER(COALESCE(email, '')) LIKE '%test%'
       OR LOWER(COALESCE(email, '')) LIKE '%internal%'
    ORDER BY customer_id
""").fetchdf()

print(result.to_string(index=False))

connection.close()