
CREATE OR REPLACE TABLE stg.order_items AS

WITH deduplicated AS (
    SELECT DISTINCT *
    FROM raw.order_items
),

cleaned AS (
    SELECT
        TRIM(line_id) AS line_id,

        CASE
            WHEN UPPER(TRIM(source_system)) = 'WEB' THEN 'WEB'
            WHEN UPPER(TRIM(source_system)) IN ('MKT', 'MARKETPLACE')
                THEN 'MKT'
            ELSE UPPER(TRIM(source_system))
        END AS source_system,

        TRIM(order_id) AS order_id,
        TRIM(product_sku) AS product_sku,

        TRY_CAST(quantity AS INTEGER) AS quantity,
        TRY_CAST(unit_price AS DECIMAL(18, 4)) AS unit_price,
        TRY_CAST(line_discount AS DECIMAL(18, 4)) AS line_discount

    FROM deduplicated
)

SELECT
    *,
    
    CASE
        WHEN quantity IS NULL THEN 'MISSING_QUANTITY'
        WHEN quantity <= 0 THEN 'NON_POSITIVE_QUANTITY'
        WHEN unit_price IS NULL THEN 'MISSING_UNIT_PRICE'
        WHEN line_discount IS NULL THEN 'MISSING_LINE_DISCOUNT'
        ELSE 'VALID'
    END AS line_quality_status,

    CASE
        WHEN quantity > 0
         AND unit_price IS NOT NULL
         AND line_discount IS NOT NULL
        THEN
            (quantity * unit_price) - line_discount
        ELSE NULL
    END AS line_net_amount

FROM cleaned;
