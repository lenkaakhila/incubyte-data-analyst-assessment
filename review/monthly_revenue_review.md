# Monthly Revenue SQL – Pull Request Review

## 1. Overall Assessment

**Status: Changes required before approval.**

The existing query has major data-grain, join, financial-definition, date-handling and data-quality issues. Its results cannot be considered reliable for CFO or Marketing revenue reporting.

## 2. Issues Identified and Recommended Fixes

### Issue 1: Marketplace orders are excluded
- **Problem:** The query reads only `orders_web`.
- **Impact:** Marketplace sales and refunds are missing, understating total business revenue.
- **Fix:** Combine WEB and MKT sources using a consistent reporting structure.

### Issue 2: Incorrect revenue calculation
- **Problem:** Uses `SUM(o.order_total)` instead of calculating sales from order-item lines.
- **Impact:** Header totals can include shipping and may contain discount inconsistencies.
- **Fix:** Calculate line-level Net Sales as `(quantity × unit_price) − line_discount` for valid order lines.

### Issue 3: Join fanout
- **Problem:** Joins orders, order items and returns directly.
- **Impact:** Multiple items and returns multiply rows, inflating sales and refunds.
- **Fix:** Aggregate sales and refunds independently at their correct grains before combining them.

### Issue 4: Incorrect order count
- **Problem:** Uses `COUNT(o.order_id)`.
- **Impact:** Duplicate joined rows inflate the order count.
- **Fix:** Count distinct composite order keys using source system and order ID.

### Issue 5: Incorrect region
- **Problem:** Uses `customers.country`.
- **Impact:** Customer country may differ from the shipping country used for financial reporting.
- **Fix:** Derive region from the order shipping country.

### Issue 6: LEFT JOIN unintentionally filters orders
- **Problem:** `r.reason <> 'Changed mind'` is in the WHERE clause.
- **Impact:** Orders without returns are removed because their return reason is NULL.
- **Fix:** Calculate refunds separately and preserve orders without returns.

### Issue 7: Excludes valid refund reasons
- **Problem:** Excludes `Changed mind`.
- **Impact:** Legitimate refunds are omitted, understating refund amounts.
- **Fix:** Include all valid refund reasons.

### Issue 8: Incomplete order-status filter
- **Problem:** Includes only `Delivered`.
- **Impact:** Valid Shipped and Returned orders are excluded.
- **Fix:** Include Delivered, Shipped and Returned statuses; exclude Cancelled and Pending.

### Issue 9: Incorrect date handling
- **Problem:** Uses a timestamp BETWEEN condition with an inclusive date boundary and does not consistently apply IST.
- **Impact:** Transactions near the reporting boundary can be assigned to the wrong financial year or excluded.
- **Fix:** Convert WEB timestamps to IST and use `>= start_date AND < next_year_start_date`.

### Issue 10: Missing currency conversion
- **Problem:** Sums INR, GBP and USD amounts without conversion.
- **Impact:** Revenue totals combine incompatible currencies.
- **Fix:** Convert to INR using the latest eligible Treasury rate published on or before the transaction date. Flag invalid or suspicious rates rather than guessing.

### Issue 11: Internal test accounts are included
- **Problem:** No exclusion for identified internal test customers.
- **Impact:** Test transactions can overstate sales and order metrics.
- **Fix:** Exclude identified internal test customer IDs from financial reporting.

### Issue 12: Unsafe join keys
- **Problem:** Joins use `order_id` alone.
- **Impact:** WEB and MKT can contain overlapping order IDs, causing incorrect cross-source matches.
- **Fix:** Use the composite key `(source_system, order_id)`.

### Issue 13: Missing data-quality controls
- **Problem:** No handling for invalid quantities, missing prices, missing currencies, missing catalogue records or unreliable FX rates.
- **Impact:** Incorrect or incomplete amounts can enter financial reporting without disclosure.
- **Fix:** Use validated staging tables, apply documented quality rules, and flag unresolved records.

## 3. Recommended Reporting Logic

The corrected reporting process should:

1. Clean and standardise both source systems.
2. Exclude internal test accounts and invalid order statuses.
3. Calculate Net Sales at order-line grain.
4. Calculate refunds independently at return-record grain.
5. Convert eligible sales and refunds to INR using the Treasury FX policy.
6. Aggregate both financial measures by reporting month and shipping region.
7. Calculate Net Revenue as Net Sales minus Refunds.
8. Count distinct valid orders without join duplication.
9. Disclose unresolved FX and data-quality exceptions.

## 4. Pull Request Recommendation

**Request changes before approval.**

The original query should not feed a CFO or Marketing financial dashboard until the above issues are resolved and the corrected results pass validation against the reporting definitions and source data.