# AI Usage Log — BrewCraft Data Craftsperson Assessment

## Purpose

AI tools were used as an assistant for SQL development, data profiling, debugging, Power BI modelling, validation and documentation. All material outputs were reviewed and tested before acceptance.

| Area | What I asked AI | What I used | What I changed or independently checked |
|---|---|---|---|
| Data profiling | Help identify missing values, duplicates, invalid records and key inconsistencies. | Profiling scripts and investigation queries. | Checked affected row counts, duplicate keys, missing values and business impact against the source data. |
| Data quality decisions | Help recommend treatment for data quality issues. | Recommendations to preserve raw data, flag unresolved records and exclude invalid financial lines. | Avoided inventing missing prices, currencies, product attributes or customer details. Kept unresolved records visible for investigation. |
| Data staging | Help design repeatable SQL staging transformations. | SQL scripts for orders, order items, returns, customers, products and FX rates. | Executed scripts and checked row counts, data types, duplicate keys and quality statuses. |
| Sales and refunds facts | Help construct financial fact tables and apply the reporting rules. | Separate sales and refund facts with transaction-date FX selection. | Verified composite source/order keys, valid statuses, test-account exclusions, FX publication dates and refund reconciliation. |
| Reporting model | Help design dimensions and relationships. | Customer, product, date and region dimensions. | Checked uniqueness, unmatched fact records, date coverage and relationship behaviour. |
| Power BI | Help create DAX measures, report visuals and regional security. | Net Revenue, Orders, AOV, Return Rate, YoY growth, target attainment and report pages. | Compared report totals with SQL, tested regional RLS roles for India, UK and US, and corrected channel-level refund filtering. |
| SQL review | Review the supplied monthly revenue SQL and suggest a corrected query. | PR review document and corrected monthly revenue SQL. | Identified join fanout, incorrect revenue basis, missing marketplace data, wrong region, return filtering and FX issues. Executed the corrected query against validated mart tables. |
| CFO memo | Help organise the financial findings into a concise memo. | FY26 performance, target comparison, channel trends and product-return findings. | Used validated report figures and explicitly identified the Marketing reconciliation as unresolved rather than inventing explanations. |

## Important corrections and lessons

1. An initial join between order lines and returns could multiply sales and refunds. Sales and refunds were therefore aggregated independently.
2. Order IDs overlapped between web and marketplace sources. Composite keys using source system and order ID were used.
3. Customer country was not used as the reporting region; shipping region was retained.
4. The original query excluded orders without returns because of a filter on the right-hand table of a LEFT JOIN. This was corrected.
5. The supplied query used order header totals instead of the defined line-level sales calculation.
6. FX rates were selected using publication and transaction-date eligibility. Suspicious or invalid rates were not automatically corrected.
7. Power BI channel revenue required channel-aware refund filtering. The DAX measure was corrected and its results checked against the channel comparison.
8. The region dimension keys were aligned with the fact-table region values after relationship validation exposed unmatched records.

## Final validation evidence

- Raw data loaded without modifying the source files.
- Staging and reporting tables checked for duplicates and key integrity.
- Sales fact: 17,988 valid reporting lines.
- Refund fact: 550 reconciled returns.
- Reporting relationships: 8 of 8 checks passed.
- Composite order keys: populated for all sales and refund fact rows.
- Power BI regional RLS tested for India, UK and US.
- Corrected monthly revenue SQL returned 36 reporting rows.
- FY26 Net Revenue from corrected SQL: **₹2,28,05,063.68**.
- FY26 unconverted sales lines: 36, flagged for review.
- FY26 unconverted refunds: 0.
- Corrected SQL totals reconciled with the Power BI regional matrix.

## Responsible AI use

AI-generated code and recommendations were treated as drafts, not unquestioned answers. Errors were investigated and corrected through source-data checks, SQL execution, Python validation and Power BI reconciliation. Unresolved business questions and data limitations are disclosed in the assessment deliverables.