
CREATE OR REPLACE TABLE stg.fx_rates AS

WITH cleaned AS (
    SELECT
        TRY_CAST(rate_date AS DATE) AS rate_date,
        UPPER(TRIM(from_currency)) AS from_currency,
        UPPER(TRIM(to_currency)) AS to_currency,
        TRY_CAST(rate AS DECIMAL(18, 8)) AS rate,
        TRY_CAST(published_at AS TIMESTAMP) AS published_at
    FROM raw.fx_rates
)

SELECT
    *,
    CASE
        WHEN rate_date IS NULL THEN 'INVALID_RATE_DATE'
        WHEN published_at IS NULL THEN 'INVALID_PUBLICATION_DATE'
        WHEN rate IS NULL OR rate <= 0 THEN 'INVALID_RATE'
        WHEN from_currency = 'GBP' AND rate < 0.1
            THEN 'SUSPICIOUS_GBP_RATE'
        ELSE 'VALID'
    END AS fx_quality_status

FROM cleaned;
