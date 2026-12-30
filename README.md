# BrewCraft Data Craftsperson Assessment

## Project Overview

This project analyses BrewCraft's FY25 and FY26 sales, refunds, customer, product, target and foreign-exchange data.

The objective is to build a reliable reporting pipeline, investigate data quality issues, create a Power BI CFO dashboard, review the supplied SQL query and communicate the financial findings.

**Reporting period:** FY25 and FY26  
**FY26:** 1 April 2025 – 31 March 2026  
**Reporting currency:** INR  
**Reporting timezone:** IST (UTC+05:30)  
**Database:** DuckDB  
**Analytics and reporting:** Python, SQL and Power BI

## Project Structure

incubyte_assessment/
│
├── data/
│   └── raw/
│       └── Brewcraft_data_pack_DC/
│           ├── customers.csv
│           ├── fx_rates.csv
│           ├── order_items.csv
│           ├── orders_marketplace.csv
│           ├── orders_web.csv
│           ├── products.csv
│           ├── returns.csv
│           ├── targets_FY26.xlsx
│           └── review/
│               └── monthly_revenue.sql
│
├── database/
│   └── brewcraft.duckdb
│
├── evidence/
│   └── Validation output files
│
├── powerbi_data/
│   ├── fact_sales.csv
│   ├── fact_refunds.csv
│   ├── dim_customer.csv
│   ├── dim_product.csv
│   ├── dim_date.csv
│   └── dim_region.csv
│
├── reports/
│   └── CFO_Memo_FY26.md
│
├── review/
│   ├── monthly_revenue_review.md
│   └── monthly_revenue_corrected.sql
│
├── sql/
│   └── 01 to 09 SQL scripts
│
├── AI_Usage_Log.md
├── data_quality_log.csv
├── README.md
├── Incubyte_CFO_Report.pbix
├── load_raw_data.py
├── export_powerbi_tables.py
├── run_review_sql.py
├── run_sql.py
├── profile_data.py
├── validate_*.py
└── Other investigation Python scripts


## Technology Stack

- Python 3.13
- DuckDB
- SQL
- pandas
- openpyxl
- Power BI Desktop
- DAX
- Power Query
- Git

## Environment Setup

Install the required Python packages:

```bash
py -3.13 -m pip install duckdb pandas openpyxl
```

Verify the installation:

```bash
py -3.13 --version
py -3.13 -m pip show duckdb pandas openpyxl
```

## Data Pipeline Execution

### 1. Load raw data

Run:

```bash
py -3.13 load_raw_data.py
```

Raw source files are loaded into the DuckDB `raw` schema without modifying the original source files.

### 2. Build staging tables

Execute the SQL scripts in the following order:

1. `01_staging_orders.sql`
2. `02_staging_order_items.sql`
3. `03_staging_returns.sql`
4. `04_staging_dimensions.sql`
5. `05_staging_fx_rates.sql`

These scripts standardise source fields, dates, currencies, statuses and data quality flags.

### 3. Build reporting facts

Execute:

6. `06_build_facts.sql`
7. `07_build_refunds.sql`

The reporting layer contains separate sales and refund fact tables to avoid join fanout.

### 4. Build dimensions and order keys

Execute:

8. `08_build_dimensions.sql`
9. `09_add_order_keys.sql`

The reporting model includes customer, product, date and region dimensions.

### 5. Export Power BI data

Run:

```bash
py -3.13 export_powerbi_tables.py
```

The reporting tables are exported into `powerbi_data/` for Power BI consumption.

### 6. Run the corrected SQL review

Run:

```bash
py -3.13 run_review_sql.py
```

The corrected monthly revenue query is stored in `review/`.

Validation output is saved in `evidence/monthly_revenue_review_validation.txt`.

## Financial Definitions

| Metric | Definition |
|---|---|
| Net Sales | Quantity × unit price − line discount |
| Refunds | Refund amounts for eligible returned order lines |
| Net Revenue | Net Sales − Refunds |
| Orders | Distinct valid orders |
| AOV | Net Sales ÷ Orders |
| Return Rate | Refunds ÷ Net Sales |
| Target Attainment | Net Revenue ÷ Target Net Revenue |

Sales are recognised on the order date. Refunds are recognised on the return date.

Eligible order statuses are Delivered, Shipped and Returned. Cancelled, Pending and internal test-account transactions are excluded.

Foreign-currency amounts are converted into INR using the latest eligible Treasury rate published on or before the relevant transaction date. Unresolved or suspicious rates are flagged rather than automatically corrected.

## Power BI Report

The Power BI report is available as:

`Incubyte_CFO_Report.pbix`

It contains:

- FY26 Financial Overview
- Returns & Product Analysis
- Financial KPI cards
- Regional target attainment
- FY25 versus FY26 comparisons
- Channel performance
- Product and category return analysis
- Monthly return trends
- Regional Row-Level Security (RLS)

RLS roles were created and tested for India, UK and US.

## Key FY26 Results

| Metric | Result |
|---|---:|
| Net Sales | ₹2,41,05,704.97 |
| Refunds | ₹13,00,641.29 |
| **Net Revenue** | **₹2,28,05,063.68** |
| Target Net Revenue | ₹2,24,00,000 |
| Target Attainment | 101.81% |
| Unconverted Sales Lines | 36 |
| Unconverted Refunds | 0 |

India exceeded its FY26 revenue target. The UK and US remained below target.

Equipment had the highest category return rate at 10.55% and contributed approximately 66.25% of FY26 refunds.

## Data Quality and Validation

The project includes a data quality log and validation evidence.

Key controls include:

- Duplicate record and business-key checks.
- Missing and invalid quantity and price checks.
- Missing customer and product reference handling.
- Internal test-account exclusions.
- Order-status and reporting-period checks.
- Composite source-system order keys.
- FX rate eligibility and conversion checks.
- Sales and refund reconciliation.
- Dimension relationship validation.
- Power BI RLS testing.

Unresolved data quality issues are documented rather than silently corrected.

See `data_quality_log.csv` and the `evidence/` folder for supporting details.

## Assessment Deliverables

- `data_quality_log.csv` — data quality investigation log.
- `sql/` — staging, fact and dimension SQL.
- `database/brewcraft.duckdb` — DuckDB reporting database.
- `powerbi_data/` — exported reporting tables.
- `Incubyte_CFO_Report.pbix` — interactive CFO report.
- `review/monthly_revenue_review.md` — original SQL review.
- `review/monthly_revenue_corrected.sql` — corrected SQL.
- `reports/CFO_Memo_FY26.md` — CFO findings and recommendations.
- `AI_Usage_Log.md` — AI usage and validation record.
- `evidence/` — validation outputs.

## Limitations

Some sales transactions remain unconverted because their currency or Treasury FX rate requires clarification. Missing product catalogue entries and unreconciled return records are documented.

The difference between the calculated FY26 Net Revenue and Marketing's reported figure requires further transaction-level reconciliation. No unsupported explanation has been assumed.