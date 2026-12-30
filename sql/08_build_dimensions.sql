
CREATE SCHEMA IF NOT EXISTS mart;

-- ============================================================
-- 1. CUSTOMER DIMENSION
-- Grain: One row per customer_id
-- ============================================================

CREATE OR REPLACE TABLE mart.dim_customer AS
SELECT
    customer_id,
    full_name,
    email,
    country,
    signup_date,
    customer_quality_status
FROM stg.customers;


-- ============================================================
-- 2. PRODUCT DIMENSION
-- Grain: One row per product_sku
-- ============================================================

CREATE OR REPLACE TABLE mart.dim_product AS
SELECT
    product_sku,
    product_name,
    category,
    list_price_inr,
    list_price_gbp,
    list_price_usd,
    updated_at,
    product_quality_status
FROM stg.products;


-- ============================================================
-- 3. DATE DIMENSION
-- Reporting period: FY25 and FY26
-- Financial year: April to March
-- Grain: One row per calendar date
-- ============================================================

CREATE OR REPLACE TABLE mart.dim_date AS

WITH date_series AS (
    SELECT
        CAST(generate_series AS DATE) AS calendar_date
    FROM generate_series(
        DATE '2024-04-01',
        DATE '2026-03-31',
        INTERVAL '1 DAY'
    )
),

date_attributes AS (
    SELECT
        calendar_date,

        YEAR(calendar_date) * 10000
            + MONTH(calendar_date) * 100
            + DAY(calendar_date) AS date_key,

        YEAR(calendar_date) AS calendar_year,

        MONTH(calendar_date) AS month_number,

        STRFTIME(calendar_date, '%B') AS month_name,

        DATE_TRUNC('month', calendar_date)::DATE AS month_start,

        QUARTER(calendar_date) AS calendar_quarter,

        DAY(calendar_date) AS day_of_month,

        STRFTIME(calendar_date, '%A') AS day_name,

        CASE
            WHEN MONTH(calendar_date) >= 4
                THEN 'FY' || RIGHT(CAST(YEAR(calendar_date) + 1 AS VARCHAR), 2)
            ELSE 'FY' || RIGHT(CAST(YEAR(calendar_date) AS VARCHAR), 2)
        END AS fiscal_year,

        CASE
            WHEN MONTH(calendar_date) >= 4
                THEN MONTH(calendar_date) - 3
            ELSE MONTH(calendar_date) + 9
        END AS fiscal_month_number

    FROM date_series
)

SELECT
    calendar_date,
    date_key,
    calendar_year,
    month_number,
    month_name,
    month_start,
    calendar_quarter,
    day_of_month,
    day_name,
    fiscal_year,
    fiscal_month_number,

    CEIL(fiscal_month_number / 3.0)::INTEGER AS fiscal_quarter

FROM date_attributes;


-- ============================================================
-- 4. REGION DIMENSION
-- Grain: One row per reporting region
-- Keys must match fact table region values exactly.
-- ============================================================

CREATE OR REPLACE TABLE mart.dim_region AS

SELECT
    'India' AS region_code,
    'India' AS region_name

UNION ALL

SELECT
    'UK' AS region_code,
    'United Kingdom' AS region_name

UNION ALL

SELECT
    'US' AS region_code,
    'United States' AS region_name;


-- ============================================================
-- END OF REPORTING DIMENSIONS
-- ============================================================
