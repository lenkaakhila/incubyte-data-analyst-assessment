
-- ============================================================
-- BREWCRAFT COFFEE CO.
-- PART B: REPORTING LAYER
-- SCRIPT: 07_build_refunds.sql
-- FACT: REFUNDS
--
-- Grain: One row per reconciled return ID
-- Business key: return_id
-- Reporting currency: INR
-- Reporting calendar: IST
--
-- Finance definition:
-- Refunds are recognized on the return date.
-- All valid refund reasons are included.
--
-- FX policy:
-- Latest eligible Treasury publication on or before
-- the return date.
-- ============================================================

CREATE SCHEMA IF NOT EXISTS mart;

CREATE OR REPLACE TABLE mart.fact_refunds AS

-- 1. Match returns to their original orders
WITH eligible_returns AS (

    SELECT
        r.return_id,
        r.source_system,
        r.order_id,
        r.product_sku,
        r.quantity AS returned_quantity,
        r.return_date,
        r.refund_amount,
        r.currency AS return_currency,
        r.return_reason AS return_reason,

        o.customer_id,
        o.region,
        o.source_channel,
        o.order_status,
        o.currency AS order_currency

    FROM stg.returns r

    INNER JOIN stg.orders o
        ON r.source_system = o.source_system
       AND r.order_id = o.order_id

    WHERE
        -- Finance-approved order statuses
        o.order_status IN ('Delivered', 'Shipped', 'Returned')

        -- Exclude identified internal test accounts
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

        -- Reporting period: FY25 and FY26
        AND r.return_date BETWEEN
            DATE '2024-04-01' AND DATE '2026-03-31'

        -- Require a verified original order currency
        AND o.currency IS NOT NULL

        -- Return currency must agree with original order currency
        AND r.currency = o.currency
),

-- 2. Find the latest eligible Treasury publication
fx_candidates AS (

    SELECT
        r.*,

        f.rate_date AS fx_rate_date,
        f.published_at AS fx_published_at,
        f.rate AS fx_rate,
        f.fx_quality_status,

        ROW_NUMBER() OVER (
            PARTITION BY r.return_id

            ORDER BY
                f.published_at DESC NULLS LAST,
                f.rate_date DESC NULLS LAST
        ) AS fx_rank

    FROM eligible_returns r

    LEFT JOIN stg.fx_rates f
        ON r.order_currency = f.from_currency

       AND f.to_currency = 'INR'

       AND f.rate_date <= r.return_date

       AND f.published_at::DATE <= r.return_date
),

-- 3. Select one FX candidate per return
selected_fx AS (

    SELECT *
    FROM fx_candidates
    WHERE fx_rank = 1
)

-- 4. Create final refunds fact
SELECT

    -- Return and order identifiers
    return_id,
    source_system,
    order_id,

    -- Dimension references
    customer_id,
    product_sku,

    -- Return details
    return_date,
    returned_quantity,
    return_reason,

    -- Business attributes
    region,
    source_channel,
    order_status,

    -- Currency and refund amount
    order_currency AS currency,
    return_currency,
    refund_amount AS refund_transaction_currency,

    -- Treasury FX audit fields
    fx_rate_date,
    fx_published_at,
    fx_rate,

    -- Reporting conversion rate
    CASE
        WHEN order_currency = 'INR'
            THEN 1

        WHEN fx_rate IS NOT NULL
             AND fx_quality_status = 'VALID'
            THEN fx_rate

        ELSE NULL
    END AS reporting_fx_rate,

    -- Refund converted to INR
    CASE
        WHEN order_currency = 'INR'
            THEN refund_amount

        WHEN fx_rate IS NOT NULL
             AND fx_quality_status = 'VALID'
            THEN refund_amount * fx_rate

        ELSE NULL
    END AS refund_amount_inr,

    -- FX conversion audit status
    CASE
        WHEN order_currency = 'INR'
            THEN 'INR_DIRECT'

        WHEN fx_rate IS NULL
            THEN 'MISSING_FX_RATE'

        WHEN fx_quality_status <> 'VALID'
            THEN fx_quality_status

        ELSE 'CONVERTED'
    END AS fx_conversion_status

FROM selected_fx;
