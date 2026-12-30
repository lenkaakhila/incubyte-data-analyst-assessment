
-- ==========================================
-- CUSTOMER STAGING
-- ==========================================

CREATE OR REPLACE TABLE stg.customers AS

WITH existing_customers AS (
    SELECT
        TRIM(customer_id) AS customer_id,
        NULLIF(TRIM(full_name), '') AS full_name,
        NULLIF(TRIM(email), '') AS email,
        UPPER(NULLIF(TRIM(country), '')) AS country,
        TRY_CAST(signup_date AS DATE) AS signup_date
    FROM raw.customers
),

missing_customers AS (
    SELECT DISTINCT
        o.customer_id
    FROM stg.orders o
    LEFT JOIN existing_customers c
        ON o.customer_id = c.customer_id
    WHERE c.customer_id IS NULL
      AND o.customer_id IS NOT NULL
)

SELECT
    customer_id,
    full_name,
    email,
    country,
    signup_date,
    CASE
        WHEN email IS NULL OR country IS NULL
            THEN 'MISSING_CUSTOMER_ATTRIBUTES'
        ELSE 'VALID'
    END AS customer_quality_status
FROM existing_customers

UNION ALL

SELECT
    customer_id,
    NULL AS full_name,
    NULL AS email,
    NULL AS country,
    NULL AS signup_date,
    'UNKNOWN_CUSTOMER' AS customer_quality_status
FROM missing_customers;


-- ==========================================
-- PRODUCT STAGING
-- ==========================================

CREATE OR REPLACE TABLE stg.products AS

WITH ranked_products AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY TRIM(product_sku)
            ORDER BY TRY_CAST(updated_at AS TIMESTAMP) DESC
        ) AS version_rank
    FROM raw.products
),

latest_products AS (
    SELECT
        TRIM(product_sku) AS product_sku,
        TRIM(product_name) AS product_name,

        CASE
            WHEN LOWER(TRIM(category)) IN (
                'coffee beans', 'coffee  beans', 'coffe beans'
            ) THEN 'Coffee Beans'

            WHEN LOWER(TRIM(category)) = 'ground coffee'
                THEN 'Ground Coffee'

            WHEN LOWER(TRIM(category)) IN (
                'equipment', 'equipments'
            ) THEN 'Equipment'

            WHEN LOWER(TRIM(category)) IN (
                'merchandise', 'merch'
            ) THEN 'Merchandise'

            WHEN LOWER(TRIM(category)) = 'subscriptions'
                THEN 'Subscriptions'

            ELSE 'Unknown'
        END AS category,

        TRY_CAST(list_price_inr AS DECIMAL(18, 4))
            AS list_price_inr,

        TRY_CAST(list_price_gbp AS DECIMAL(18, 4))
            AS list_price_gbp,

        TRY_CAST(list_price_usd AS DECIMAL(18, 4))
            AS list_price_usd,

        TRY_CAST(updated_at AS TIMESTAMP) AS updated_at

    FROM ranked_products
    WHERE version_rank = 1
),

missing_products AS (
    SELECT DISTINCT
        TRIM(i.product_sku) AS product_sku
    FROM stg.order_items i
    LEFT JOIN latest_products p
        ON TRIM(i.product_sku) = p.product_sku
    WHERE p.product_sku IS NULL
      AND i.product_sku IS NOT NULL
)

SELECT
    product_sku,
    product_name,
    category,
    list_price_inr,
    list_price_gbp,
    list_price_usd,
    updated_at,
    CASE
        WHEN category = 'Unknown' THEN 'UNKNOWN_CATEGORY'
        ELSE 'VALID'
    END AS product_quality_status
FROM latest_products

UNION ALL

SELECT
    product_sku,
    NULL AS product_name,
    'Unknown' AS category,
    NULL AS list_price_inr,
    NULL AS list_price_gbp,
    NULL AS list_price_usd,
    NULL AS updated_at,
    'MISSING_PRODUCT_CATALOGUE' AS product_quality_status
FROM missing_products;
