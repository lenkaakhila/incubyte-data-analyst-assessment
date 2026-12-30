-- Corrected monthly revenue query
-- Reporting period: FY26 (01-Apr-2025 to 31-Mar-2026)
-- Reporting currency: INR
-- Sales recognised on order date; refunds on return date.
-- Sales and refunds are aggregated independently to prevent join fanout.

WITH monthly_sales AS (
    SELECT
        DATE_TRUNC('month', order_date_ist)::DATE AS month,
        region,
        SUM(net_sales_inr) AS net_sales,
        COUNT(DISTINCT order_key) AS orders,
        COUNT(*) FILTER (
            WHERE net_sales_inr IS NULL
        ) AS unconverted_sales_lines
    FROM mart.fact_sales
    WHERE order_date_ist >= DATE '2025-04-01'
      AND order_date_ist <  DATE '2026-04-01'
      AND order_status IN ('Delivered', 'Shipped', 'Returned')
    GROUP BY 1, 2
),

monthly_refunds AS (
    SELECT
        DATE_TRUNC('month', return_date)::DATE AS month,
        region,
        SUM(refund_amount_inr) AS refunds,
        COUNT(*) FILTER (
            WHERE refund_amount_inr IS NULL
        ) AS unconverted_refunds
    FROM mart.fact_refunds
    WHERE return_date >= DATE '2025-04-01'
      AND return_date <  DATE '2026-04-01'
      AND order_status IN ('Delivered', 'Shipped', 'Returned')
    GROUP BY 1, 2
)

SELECT
    COALESCE(s.month, r.month) AS month,
    COALESCE(s.region, r.region) AS region,

    s.net_sales,
    COALESCE(s.orders, 0) AS orders,

    s.net_sales / NULLIF(s.orders, 0) AS aov,

    r.refunds,

    COALESCE(s.net_sales, 0)
        - COALESCE(r.refunds, 0) AS net_revenue,

    COALESCE(s.unconverted_sales_lines, 0)
        AS unconverted_sales_lines,

    COALESCE(r.unconverted_refunds, 0)
        AS unconverted_refunds

FROM monthly_sales s
FULL OUTER JOIN monthly_refunds r
    ON s.month = r.month
   AND s.region = r.region

ORDER BY 1, 2;