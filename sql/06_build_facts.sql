
-- ============================================================
-- BREWCRAFT COFFEE CO.
-- PART B: REPORTING LAYER
-- SCRIPT: 06_build_facts.sql
-- FACT: SALES
--
-- Grain: One row per valid order line
-- Business key: source_system + line_id
-- Reporting currency: INR
-- Reporting calendar: IST
--
-- Finance definition:
-- Net Sales = (Quantity * Unit Price) - Line Discount
-- Shipping and tax are excluded.
--
-- FX policy:
-- Latest eligible Treasury publication on or before
-- the transaction date.
-- ============================================================

CREATE SCHEMA IF NOT EXISTS mart;

CREATE OR REPLACE TABLE mart.fact_sales AS

-- ------------------------------------------------------------
-- 1. Select eligible orders
-- ------------------------------------------------------------

WITH eligible_orders AS (

    SELECT
        o.*

    FROM stg.orders o

    WHERE
        -- Finance-approved order statuses
        o.order_status IN ('Delivered', 'Shipped', 'Returned')

        -- Exclude the eight identified internal test accounts
        AND (
            o.customer_id IS NULL
            OR o.customer_id NOT IN (
                'C11501',
                'C11502',
                'C11503',
                'C11504',
                'C11505',
                'C11506',
                'C11507',
                'C11508'
            )
        )

        -- Reporting scope: FY25 and FY26
        -- Dates are already converted to IST
        AND o.order_date_ist BETWEEN
            DATE '2024-04-01' AND DATE '2026-03-31'
),

-- ------------------------------------------------------------
-- 2. Select valid sales order lines
-- ------------------------------------------------------------

valid_sales_lines AS (

    SELECT
        o.source_system,
        o.order_id,
        o.customer_id,

        o.order_ts_ist,
        o.order_date_ist,

        o.region,
        o.currency,
        o.order_status,
        o.source_channel,

        i.line_id,
        i.product_sku,
        i.quantity,
        i.unit_price,
        i.line_discount,
        i.line_net_amount

    FROM eligible_orders o

    INNER JOIN stg.order_items i
        ON o.source_system = i.source_system
       AND o.order_id = i.order_id

    WHERE
        -- Exclude missing prices and non-positive quantities
        i.line_quality_status = 'VALID'
),

-- ------------------------------------------------------------
-- 3. Find the latest eligible Treasury publication
--
-- Eligibility:
-- Rate date must be on or before transaction date.
-- Publication date must be on or before transaction date.
--
-- Rank by publication timestamp first.
-- Preserve invalid rates so that an invalid latest
-- publication is not silently replaced by an older rate.
--
-- For marketplace orders, only a date is available.
-- Therefore, same-day publications are considered eligible.
-- ------------------------------------------------------------

fx_candidates AS (

    SELECT
        s.*,

        f.rate_date AS fx_rate_date,
        f.published_at AS fx_published_at,
        f.rate AS fx_rate,
        f.fx_quality_status,

        ROW_NUMBER() OVER (
            PARTITION BY
                s.source_system,
                s.line_id

            ORDER BY
                f.published_at DESC NULLS LAST,
                f.rate_date DESC NULLS LAST
        ) AS fx_rank

    FROM valid_sales_lines s

    LEFT JOIN stg.fx_rates f
        ON s.currency = f.from_currency

       AND f.to_currency = 'INR'

       AND f.rate_date <= s.order_date_ist

       AND f.published_at::DATE <= s.order_date_ist
),

-- ------------------------------------------------------------
-- 4. Select one FX candidate per sales line
-- ------------------------------------------------------------

selected_fx AS (

    SELECT *

    FROM fx_candidates

    WHERE fx_rank = 1
)

-- ------------------------------------------------------------
-- 5. Create final sales fact
-- ------------------------------------------------------------

SELECT

    -- Source and business identifiers
    source_system,
    order_id,
    line_id,

    -- Dimension references
    customer_id,
    product_sku,

    -- Reporting dates
    order_ts_ist,
    order_date_ist,

    -- Order attributes
    region,
    source_channel,
    order_status,

    -- Transaction details
    currency,
    quantity,
    unit_price,
    line_discount,

    -- Net Sales in original transaction currency
    line_net_amount AS net_sales_transaction_currency,

    -- Treasury FX details
    fx_rate_date,
    fx_published_at,
    fx_rate,

    -- Reporting conversion rate
    CASE
        WHEN currency IS NULL
            THEN NULL

        WHEN currency = 'INR'
            THEN 1

        WHEN fx_rate IS NOT NULL
             AND fx_quality_status = 'VALID'
            THEN fx_rate

        ELSE NULL
    END AS reporting_fx_rate,

    -- Net Sales converted into INR
    CASE
        WHEN currency IS NULL
            THEN NULL

        WHEN currency = 'INR'
            THEN line_net_amount

        WHEN fx_rate IS NOT NULL
             AND fx_quality_status = 'VALID'
            THEN line_net_amount * fx_rate

        ELSE NULL
    END AS net_sales_inr,

    -- FX conversion audit status
    CASE
        WHEN currency IS NULL
            THEN 'MISSING_CURRENCY'

        WHEN currency = 'INR'
            THEN 'INR_DIRECT'

        WHEN fx_rate IS NULL
            THEN 'MISSING_FX_RATE'

        WHEN fx_quality_status <> 'VALID'
            THEN fx_quality_status

        ELSE 'CONVERTED'
    END AS fx_conversion_status

FROM selected_fx;
