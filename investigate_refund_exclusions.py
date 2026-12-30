
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 70)
print("REFUND EXCLUSION INVESTIGATION")
print("=" * 70)

query = """
WITH return_analysis AS (
    SELECT
        r.return_id,
        r.source_system,
        r.order_id,
        r.return_date,
        r.refund_amount,
        r.currency AS return_currency,
        o.customer_id,
        o.order_status,
        o.currency AS order_currency,
        o.order_id AS matched_order_id,

        CASE
            WHEN o.order_id IS NULL
                THEN 'MISSING_PARENT_ORDER'

            WHEN o.customer_id IN (
                'C11501', 'C11502', 'C11503', 'C11504',
                'C11505', 'C11506', 'C11507', 'C11508'
            )
                THEN 'INTERNAL_TEST_ACCOUNT'

            WHEN o.order_status NOT IN (
                'Delivered', 'Shipped', 'Returned'
            )
                THEN 'INVALID_ORDER_STATUS'

            WHEN r.return_date < DATE '2024-04-01'
              OR r.return_date > DATE '2026-03-31'
                THEN 'OUTSIDE_REPORTING_PERIOD'

            WHEN o.currency IS NULL
                THEN 'MISSING_ORDER_CURRENCY'

            WHEN r.currency <> o.currency
                THEN 'CURRENCY_MISMATCH'

            ELSE 'SHOULD_BE_INCLUDED'
        END AS exclusion_reason

    FROM stg.returns r

    LEFT JOIN stg.orders o
        ON r.source_system = o.source_system
       AND r.order_id = o.order_id
)

SELECT
    exclusion_reason,
    COUNT(*) AS return_records,
    SUM(refund_amount) AS refund_amount_transaction_currency
FROM return_analysis
GROUP BY exclusion_reason
ORDER BY exclusion_reason
"""

print("\n1. ALL RETURNS CLASSIFIED BY REASON")
print(connection.execute(query).fetchdf().to_string(index=False))

print("\n2. RETURNS THAT SHOULD BE INCLUDED BUT ARE MISSING FROM FACT")

missing_query = """
WITH eligible AS (
    SELECT
        r.return_id,
        r.source_system,
        r.order_id,
        r.return_date,
        r.refund_amount,
        r.currency,
        o.customer_id,
        o.currency AS order_currency,
        o.order_status
    FROM stg.returns r
    INNER JOIN stg.orders o
        ON r.source_system = o.source_system
       AND r.order_id = o.order_id
    WHERE
        o.order_status IN ('Delivered', 'Shipped', 'Returned')
        AND (
            o.customer_id IS NULL
            OR o.customer_id NOT IN (
                'C11501', 'C11502', 'C11503', 'C11504',
                'C11505', 'C11506', 'C11507', 'C11508'
            )
        )
        AND r.return_date BETWEEN
            DATE '2024-04-01' AND DATE '2026-03-31'
        AND o.currency IS NOT NULL
        AND r.currency = o.currency
)

SELECT
    e.return_id,
    e.source_system,
    e.order_id,
    e.return_date,
    e.refund_amount,
    e.currency,
    e.order_status
FROM eligible e
LEFT JOIN mart.fact_refunds f
    ON e.return_id = f.return_id
WHERE f.return_id IS NULL
ORDER BY e.return_id
"""

print(connection.execute(missing_query).fetchdf().to_string(index=False))

connection.close()

print("\nREFUND EXCLUSION INVESTIGATION COMPLETED")
