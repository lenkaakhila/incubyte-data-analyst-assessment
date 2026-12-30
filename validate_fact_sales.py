
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("FACT SALES VALIDATION")
print("=" * 65)

# 1. Total rows and distinct orders
print("\n1. OVERALL SALES SUMMARY")

print(connection.execute("""
    SELECT
        COUNT(*) AS sales_lines,
        COUNT(DISTINCT source_system || '-' || order_id)
            AS distinct_orders,
        COUNT(DISTINCT customer_id) AS distinct_customers,
        COUNT(DISTINCT product_sku) AS distinct_products
    FROM mart.fact_sales
""").fetchdf().to_string(index=False))

# 2. Duplicate business keys
print("\n2. DUPLICATE SALES LINE CHECK")

print(connection.execute("""
    SELECT COUNT(*) AS duplicate_line_keys
    FROM (
        SELECT source_system, line_id
        FROM mart.fact_sales
        GROUP BY source_system, line_id
        HAVING COUNT(*) > 1
    ) duplicates
""").fetchdf().to_string(index=False))

# 3. Sales by source, region and currency
print("\n3. SALES BY SOURCE, REGION AND CURRENCY")

print(connection.execute("""
    SELECT
        source_system,
        region,
        currency,
        COUNT(*) AS sales_lines,
        SUM(net_sales_transaction_currency)
            AS transaction_currency_sales,
        SUM(net_sales_inr) AS net_sales_inr
    FROM mart.fact_sales
    GROUP BY source_system, region, currency
    ORDER BY source_system, region, currency
""").fetchdf().to_string(index=False))

# 4. FX conversion status
print("\n4. FX CONVERSION STATUS")

print(connection.execute("""
    SELECT
        fx_conversion_status,
        COUNT(*) AS sales_lines,
        SUM(net_sales_transaction_currency)
            AS transaction_currency_sales,
        SUM(net_sales_inr) AS net_sales_inr
    FROM mart.fact_sales
    GROUP BY fx_conversion_status
    ORDER BY fx_conversion_status
""").fetchdf().to_string(index=False))

# 5. Internal test account exclusion
print("\n5. INTERNAL TEST ACCOUNT CHECK")

print(connection.execute("""
    SELECT COUNT(*) AS test_account_lines
    FROM mart.fact_sales
    WHERE customer_id IN (
        'C11501', 'C11502', 'C11503', 'C11504',
        'C11505', 'C11506', 'C11507', 'C11508'
    )
""").fetchdf().to_string(index=False))

# 6. Invalid statuses and dates
print("\n6. STATUS AND DATE CHECK")

print(connection.execute("""
    SELECT
        COUNT(*) FILTER (
            WHERE order_status NOT IN
                ('Delivered', 'Shipped', 'Returned')
        ) AS invalid_status_lines,

        COUNT(*) FILTER (
            WHERE order_date_ist < DATE '2024-04-01'
               OR order_date_ist > DATE '2026-03-31'
        ) AS out_of_scope_date_lines,

        COUNT(*) FILTER (
            WHERE order_date_ist = DATE '1900-01-01'
        ) AS suspicious_1900_lines,

        COUNT(*) FILTER (
            WHERE region IS NULL
        ) AS missing_region_lines,

        COUNT(*) FILTER (
            WHERE currency IS NULL
        ) AS missing_currency_lines

    FROM mart.fact_sales
""").fetchdf().to_string(index=False))

# 7. Sales line quality
print("\n7. SALES LINE QUALITY CHECK")

print(connection.execute("""
    SELECT
        COUNT(*) FILTER (
            WHERE quantity <= 0
        ) AS non_positive_quantity_lines,

        COUNT(*) FILTER (
            WHERE unit_price IS NULL
        ) AS missing_unit_price_lines,

        COUNT(*) FILTER (
            WHERE line_discount IS NULL
        ) AS missing_discount_lines,

        COUNT(*) FILTER (
            WHERE net_sales_inr IS NULL
        ) AS lines_without_inr_value

    FROM mart.fact_sales
""").fetchdf().to_string(index=False))

connection.close()

print("\nFACT SALES VALIDATION COMPLETED")
