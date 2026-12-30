
CREATE OR REPLACE TABLE stg.returns AS

WITH deduplicated AS (
    SELECT DISTINCT *
    FROM raw.returns
),

cleaned AS (
    SELECT
        TRIM(return_id) AS return_id,

        CASE
            WHEN UPPER(TRIM(source_system)) = 'WEB' THEN 'WEB'
            WHEN UPPER(TRIM(source_system)) IN ('MKT', 'MARKETPLACE')
                THEN 'MKT'
            ELSE UPPER(TRIM(source_system))
        END AS source_system,

        TRIM(order_id) AS order_id,
        TRIM(product_sku) AS product_sku,

        TRY_CAST(quantity AS INTEGER) AS quantity,
        TRY_CAST(return_date AS DATE) AS return_date,

        TRY_CAST(refund_amount AS DECIMAL(18, 4)) AS refund_amount,

        UPPER(TRIM(currency)) AS currency,
        TRIM(reason) AS return_reason

    FROM deduplicated
)

SELECT
    *,

    CASE
        WHEN return_date IS NULL THEN 'MISSING_RETURN_DATE'
        WHEN refund_amount IS NULL THEN 'MISSING_REFUND_AMOUNT'
        WHEN refund_amount <= 0 THEN 'INVALID_REFUND_AMOUNT'
        WHEN quantity IS NULL OR quantity <= 0 THEN 'INVALID_RETURN_QUANTITY'
        ELSE 'VALID'
    END AS return_quality_status

FROM cleaned;
