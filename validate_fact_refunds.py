
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("FACT REFUNDS VALIDATION")
print("=" * 65)

# 1. Overall refund summary
print("\n1. OVERALL REFUND SUMMARY")

print(connection.execute("""
    SELECT
        COUNT(*) AS refund_records,
        COUNT(DISTINCT return_id) AS distinct_return_ids,
        COUNT(DISTINCT order_id) AS distinct_orders,
        COUNT(DISTINCT customer_id) AS distinct_customers,
        COUNT(DISTINCT product_sku) AS distinct_products
    FROM mart.fact_refunds
""").fetchdf().to_string(index=False))

# 2. Duplicate return IDs
print("\n2. DUPLICATE RETURN ID CHECK")

print(connection.execute("""
    SELECT COUNT(*) AS duplicate_return_ids
    FROM (
        SELECT return_id
        FROM mart.fact_refunds
        GROUP BY return_id
        HAVING COUNT(*) > 1
    ) duplicates
""").fetchdf().to_string(index=False))

# 3. Refunds by source, region and currency
print("\n3. REFUNDS BY SOURCE, REGION AND CURRENCY")

print(connection.execute("""
    SELECT
        source_system,
        region,
        currency,
        COUNT(*) AS refund_records,
        SUM(refund_transaction_currency) AS transaction_refunds,
        SUM(refund_amount_inr) AS refunds_inr
    FROM mart.fact_refunds
    GROUP BY source_system, region, currency
    ORDER BY source_system, region, currency
""").fetchdf().to_string(index=False))

# 4. Refund reasons
print("\n4. REFUNDS BY REASON")

print(connection.execute("""
    SELECT
        return_reason,
        COUNT(*) AS refund_records,
        SUM(refund_amount_inr) AS refunds_inr
    FROM mart.fact_refunds
    GROUP BY return_reason
    ORDER BY refund_records DESC
""").fetchdf().to_string(index=False))

# 5. FX conversion status
print("\n5. REFUND FX CONVERSION STATUS")

print(connection.execute("""
    SELECT
        fx_conversion_status,
        COUNT(*) AS refund_records,
        SUM(refund_transaction_currency) AS transaction_refunds,
        SUM(refund_amount_inr) AS refunds_inr
    FROM mart.fact_refunds
    GROUP BY fx_conversion_status
    ORDER BY fx_conversion_status
""").fetchdf().to_string(index=False))

# 6. Test account check
print("\n6. INTERNAL TEST ACCOUNT CHECK")

print(connection.execute("""
    SELECT COUNT(*) AS test_account_refunds
    FROM mart.fact_refunds
    WHERE customer_id IN (
        'C11501', 'C11502', 'C11503', 'C11504',
        'C11505', 'C11506', 'C11507', 'C11508'
    )
""").fetchdf().to_string(index=False))

# 7. Date, quantity and currency checks
print("\n7. DATA QUALITY CHECK")

print(connection.execute("""
    SELECT
        COUNT(*) FILTER (
            WHERE return_date < DATE '2024-04-01'
               OR return_date > DATE '2026-03-31'
        ) AS out_of_scope_dates,

        COUNT(*) FILTER (
            WHERE returned_quantity <= 0
        ) AS invalid_return_quantities,

        COUNT(*) FILTER (
            WHERE currency IS NULL
        ) AS missing_currency,

        COUNT(*) FILTER (
            WHERE return_currency <> currency
        ) AS currency_mismatches,

        COUNT(*) FILTER (
            WHERE return_reason IS NULL
        ) AS missing_return_reasons

    FROM mart.fact_refunds
""").fetchdf().to_string(index=False))

connection.close()

print("\nFACT REFUNDS VALIDATION COMPLETED")
