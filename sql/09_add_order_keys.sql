
-- ============================================================
-- ADD COMPOSITE ORDER KEYS
-- Purpose: Distinguish overlapping WEB and MKT order IDs.
-- ============================================================

-- SALES FACT

ALTER TABLE mart.fact_sales
ADD COLUMN IF NOT EXISTS order_key VARCHAR;

UPDATE mart.fact_sales
SET order_key = source_system || '|' || order_id
WHERE order_key IS NULL;


-- REFUNDS FACT

ALTER TABLE mart.fact_refunds
ADD COLUMN IF NOT EXISTS order_key VARCHAR;

UPDATE mart.fact_refunds
SET order_key = source_system || '|' || order_id
WHERE order_key IS NULL;


-- ============================================================
-- END
-- ============================================================
