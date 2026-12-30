import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("INTERNAL TEST ACCOUNT IMPACT")
print("=" * 65)

query = """
WITH test_customers AS (
    SELECT customer_id
    FROM stg.customers
    WHERE LOWER(COALESCE(full_name, '')) LIKE '%test%'
       OR LOWER(COALESCE(email, '')) LIKE '%test%'
       OR LOWER(COALESCE(email, '')) LIKE '%internal%'
       OR LOWER(COALESCE(full_name, '')) LIKE '%internal%'
),

test_orders AS (
    SELECT o.*
    FROM stg.orders o
    JOIN test_customers t
      ON o.customer_id = t.customer_id
)

SELECT
    o.source_system,
    o.currency,
    o.order_status,
    COUNT(DISTINCT o.order_id) AS order_count,
    COUNT(i.line_id) AS line_count,
    SUM(
        CASE
            WHEN i.line_quality_status = 'VALID'
            THEN i.line_net_amount
            ELSE 0
        END
    ) AS potential_line_sales
FROM test_orders o
LEFT JOIN stg.order_items i
    ON o.source_system = i.source_system
   AND o.order_id = i.order_id
GROUP BY
    o.source_system,
    o.currency,
    o.order_status
ORDER BY
    o.source_system,
    o.currency,
    o.order_status
"""

result = connection.execute(query).fetchdf()
print(result.to_string(index=False))

connection.close()