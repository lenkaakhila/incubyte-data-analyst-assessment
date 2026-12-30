import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

checks = {
    "Orders by source, region, currency and status": """
        SELECT
            source_system,
            region,
            currency,
            order_status,
            COUNT(*) AS orders
        FROM stg.orders
        GROUP BY ALL
        ORDER BY source_system, region, currency, order_status
    """,

    "Order date range and unusual dates": """
        SELECT
            source_system,
            MIN(order_date_ist) AS earliest_date,
            MAX(order_date_ist) AS latest_date,
            COUNT(*) FILTER (
                WHERE order_date_ist = DATE '1900-01-01'
            ) AS suspicious_1900_dates,
            COUNT(*) FILTER (
                WHERE order_date_ist > DATE '2026-04-01'
            ) AS dates_after_extract
        FROM stg.orders
        GROUP BY source_system
    """,

    "Order-item quality status": """
        SELECT
            line_quality_status,
            COUNT(*) AS lines
        FROM stg.order_items
        GROUP BY line_quality_status
        ORDER BY line_quality_status
    """,

    "Order currencies": """
        SELECT
            source_system,
            currency,
            COUNT(*) AS orders
        FROM stg.orders
        GROUP BY source_system, currency
        ORDER BY source_system, currency
    """,

    "Customer columns": """
        DESCRIBE SELECT * FROM stg.customers
    """
}

for title, query in checks.items():
    print("\n" + "=" * 65)
    print(title.upper())
    print("=" * 65)

    result = connection.execute(query).fetchdf()
    print(result.to_string(index=False))

connection.close()