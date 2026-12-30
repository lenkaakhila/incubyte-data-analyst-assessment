
CREATE SCHEMA IF NOT EXISTS stg;

-- WEB ORDERS: remove exact duplicate records and standardize fields.
CREATE OR REPLACE TABLE stg.orders_web AS
WITH deduplicated AS (
    SELECT DISTINCT *
    FROM raw.orders_web
),
cleaned AS (
    SELECT
        'WEB' AS source_system,
        TRIM(order_id) AS order_id,
        TRIM(customer_id) AS customer_id,

        TRY_CAST(order_ts AS TIMESTAMPTZ) AS order_ts_utc,

        TIMEZONE(
            'Asia/Kolkata',
            TRY_CAST(order_ts AS TIMESTAMPTZ)
        ) AS order_ts_ist,

        CAST(
            TIMEZONE(
                'Asia/Kolkata',
                TRY_CAST(order_ts AS TIMESTAMPTZ)
            ) AS DATE
        ) AS order_date_ist,

        UPPER(TRIM(country_code)) AS country_code,
        CASE UPPER(TRIM(country_code))
            WHEN 'IN' THEN 'India'
            WHEN 'GB' THEN 'UK'
            WHEN 'US' THEN 'US'
            ELSE 'Unknown'
        END AS region,
        UPPER(TRIM(currency)) AS currency,

        CASE
            WHEN LOWER(TRIM(status)) = 'delivered' THEN 'Delivered'
            WHEN LOWER(TRIM(status)) = 'shipped' THEN 'Shipped'
            WHEN LOWER(TRIM(status)) = 'returned' THEN 'Returned'
            WHEN LOWER(TRIM(status)) IN ('cancelled', 'canceled')
                THEN 'Cancelled'
            WHEN LOWER(TRIM(status)) = 'pending' THEN 'Pending'
            ELSE TRIM(status)
        END AS order_status,

        TRY_CAST(subtotal AS DECIMAL(18, 4)) AS subtotal,
        TRY_CAST(discount AS DECIMAL(18, 4)) AS discount,
        TRY_CAST(shipping AS DECIMAL(18, 4)) AS shipping,
        TRY_CAST(order_total AS DECIMAL(18, 4)) AS order_total,

        'WEB' AS source_channel
    FROM deduplicated
)
SELECT *
FROM cleaned;


-- MARKETPLACE ORDERS: keep the latest snapshot for each order.
CREATE OR REPLACE TABLE stg.orders_marketplace AS
WITH ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY TRIM(OrderNo)
            ORDER BY TRY_CAST(ExtractedAt AS TIMESTAMP) DESC
        ) AS snapshot_rank
    FROM raw.orders_marketplace
),
latest_snapshot AS (
    SELECT *
    FROM ranked
    WHERE snapshot_rank = 1
)
SELECT
    'MKT' AS source_system,
    TRIM(OrderNo) AS order_id,
    TRIM(CustomerRef) AS customer_id,

    CAST(NULL AS TIMESTAMPTZ) AS order_ts_utc,
    CAST(NULL AS TIMESTAMP) AS order_ts_ist,

    COALESCE(
        TRY_STRPTIME(TRIM(OrderDate), '%d-%m-%Y'),
        TRY_STRPTIME(TRIM(OrderDate), '%Y/%m/%d')
    )::DATE AS order_date_ist,

    -- Marketplace source does not provide a separate country field.
    CAST(NULL AS VARCHAR) AS country_code,
    CASE UPPER(TRIM(Ccy))
        WHEN 'INR' THEN 'India'
        WHEN 'GBP' THEN 'UK'
        ELSE 'Unknown'
    END AS region,

    UPPER(TRIM(Ccy)) AS currency,

    CASE UPPER(TRIM(OrderStatus))
        WHEN 'COMPLETED' THEN 'Delivered'
        WHEN 'IN_TRANSIT' THEN 'Shipped'
        WHEN 'RETURNED' THEN 'Returned'
        WHEN 'CANCELLED' THEN 'Cancelled'
        WHEN 'PROCESSING' THEN 'Pending'
        ELSE TRIM(OrderStatus)
    END AS order_status,

    TRY_CAST(GrossAmount AS DECIMAL(18, 4)) AS subtotal,
    TRY_CAST(Discount AS DECIMAL(18, 4)) AS discount,
    TRY_CAST(ShippingFee AS DECIMAL(18, 4)) AS shipping,
    TRY_CAST(NetAmount AS DECIMAL(18, 4)) AS order_total,

    'MKT' AS source_channel

FROM latest_snapshot;


-- COMBINE BOTH ORDER SOURCES.
CREATE OR REPLACE TABLE stg.orders AS
SELECT * FROM stg.orders_web
UNION ALL
SELECT * FROM stg.orders_marketplace;
