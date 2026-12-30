
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("FACT SALES FX SELECTION VALIDATION")
print("=" * 65)

# 1. Check whether the selected FX publication is the latest eligible one
print("\n1. LATEST ELIGIBLE TREASURY RATE CHECK")

print(connection.execute("""
    WITH expected_rates AS (
        SELECT
            f.source_system,
            f.line_id,
            (
                SELECT r.published_at
                FROM stg.fx_rates r
                WHERE r.from_currency = f.currency
                  AND r.to_currency = 'INR'
                  AND r.rate_date <= f.order_date_ist
                  AND r.published_at::DATE <= f.order_date_ist
                ORDER BY
                    r.published_at DESC,
                    r.rate_date DESC
                LIMIT 1
            ) AS expected_published_at,

            (
                SELECT r.rate_date
                FROM stg.fx_rates r
                WHERE r.from_currency = f.currency
                  AND r.to_currency = 'INR'
                  AND r.rate_date <= f.order_date_ist
                  AND r.published_at::DATE <= f.order_date_ist
                ORDER BY
                    r.published_at DESC,
                    r.rate_date DESC
                LIMIT 1
            ) AS expected_rate_date

        FROM mart.fact_sales f
        WHERE f.currency IN ('GBP', 'USD')
    )

    SELECT
        COUNT(*) AS foreign_currency_lines,

        COUNT(*) FILTER (
            WHERE f.fx_published_at
                IS DISTINCT FROM e.expected_published_at
        ) AS publication_mismatches,

        COUNT(*) FILTER (
            WHERE f.fx_rate_date
                IS DISTINCT FROM e.expected_rate_date
        ) AS rate_date_mismatches

    FROM mart.fact_sales f
    JOIN expected_rates e
      ON f.source_system = e.source_system
     AND f.line_id = e.line_id
""").fetchdf().to_string(index=False))

# 2. Check that no future-dated FX rates were selected
print("\n2. FX DATE ELIGIBILITY CHECK")

print(connection.execute("""
    SELECT
        COUNT(*) FILTER (
            WHERE fx_rate_date > order_date_ist
        ) AS future_rate_date_lines,

        COUNT(*) FILTER (
            WHERE CAST(fx_published_at AS DATE) > order_date_ist
        ) AS future_publication_lines

    FROM mart.fact_sales
    WHERE currency IN ('GBP', 'USD')
""").fetchdf().to_string(index=False))

# 3. Review selected rates by quality status
print("\n3. SELECTED FX RATES BY QUALITY")

print(connection.execute("""
    SELECT
        fx_conversion_status,
        currency,
        fx_rate_date,
        fx_published_at,
        fx_rate,
        COUNT(*) AS affected_sales_lines

    FROM mart.fact_sales

    WHERE fx_conversion_status IN (
        'INVALID_RATE',
        'SUSPICIOUS_GBP_RATE'
    )

    GROUP BY
        fx_conversion_status,
        currency,
        fx_rate_date,
        fx_published_at,
        fx_rate

    ORDER BY
        currency,
        fx_rate_date,
        fx_published_at
""").fetchdf().to_string(index=False))

connection.close()

print("\nFX SELECTION VALIDATION COMPLETED")
