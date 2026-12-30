
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("FACT REFUNDS FX SELECTION VALIDATION")
print("=" * 65)

# 1. Verify latest eligible Treasury publication
print("\n1. LATEST ELIGIBLE TREASURY RATE CHECK")

print(connection.execute("""
    WITH expected_fx AS (
        SELECT
            r.return_id,
            f.published_at,
            f.rate_date,
            ROW_NUMBER() OVER (
                PARTITION BY r.return_id
                ORDER BY
                    f.published_at DESC NULLS LAST,
                    f.rate_date DESC NULLS LAST
            ) AS rn
        FROM mart.fact_refunds r
        INNER JOIN stg.fx_rates f
            ON r.currency = f.from_currency
           AND f.to_currency = 'INR'
           AND f.rate_date <= r.return_date
           AND f.published_at::DATE <= r.return_date
        WHERE r.currency <> 'INR'
    ),
    expected AS (
        SELECT *
        FROM expected_fx
        WHERE rn = 1
    )
    SELECT
        COUNT(*) AS foreign_currency_returns,
        COUNT(*) FILTER (
            WHERE r.fx_published_at <> e.published_at
               OR r.fx_published_at IS NULL
        ) AS publication_mismatches,
        COUNT(*) FILTER (
            WHERE r.fx_rate_date <> e.rate_date
               OR r.fx_rate_date IS NULL
        ) AS rate_date_mismatches
    FROM mart.fact_refunds r
    INNER JOIN expected e
        ON r.return_id = e.return_id
""").fetchdf().to_string(index=False))

# 2. Verify date eligibility
print("\n2. FX DATE ELIGIBILITY CHECK")

print(connection.execute("""
    SELECT
        COUNT(*) FILTER (
            WHERE fx_rate_date > return_date
        ) AS future_rate_date_returns,

        COUNT(*) FILTER (
            WHERE fx_published_at::DATE > return_date
        ) AS future_publication_returns

    FROM mart.fact_refunds
    WHERE currency <> 'INR'
""").fetchdf().to_string(index=False))

# 3. Show selected rates by quality
print("\n3. SELECTED FX RATES BY QUALITY")

print(connection.execute("""
    SELECT
        fx_conversion_status,
        currency,
        fx_rate_date,
        fx_published_at,
        fx_rate,
        COUNT(*) AS affected_refund_records
    FROM mart.fact_refunds
    WHERE currency <> 'INR'
    GROUP BY
        fx_conversion_status,
        currency,
        fx_rate_date,
        fx_published_at,
        fx_rate
    ORDER BY
        currency,
        fx_rate_date
""").fetchdf().to_string(index=False))

connection.close()

print("\nREFUND FX SELECTION VALIDATION COMPLETED")
