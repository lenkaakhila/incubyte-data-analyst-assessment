# BrewCraft — FY26 CFO Performance Memo

**Reporting period:** 1 April 2025 – 31 March 2026  
**Reporting currency:** INR  
**Prepared by:** Data Analytics Team

## 1. FY26 financial performance vs target

FY26 Net Revenue was **₹2,28,05,063.68**, against a target of **₹2,24,00,000**, achieving **101.81%** of target.

| Region | Net Revenue | Target | Attainment |
|---|---:|---:|---:|
| India | ₹1,28,52,676.02 | ₹1,12,25,000 | 114.50% |
| UK | ₹57,98,622.54 | ₹64,75,000 | 89.55% |
| US | ₹41,53,765.12 | ₹47,00,000 | 88.38% |
| **Total** | **₹2,28,05,063.68** | **₹2,24,00,000** | **101.81%** |

India exceeded its target and compensated for the UK and US shortfalls. The UK and US require attention to improve target attainment.

## 2. FY26 vs FY25 — regional and channel performance

Total Net Revenue increased from **₹1,90,64,514.50 in FY25** to **₹2,28,05,063.68 in FY26**, representing **19.62% growth**.

- **India:** +38.80% (approximately ₹35.93 lakh).
- **UK:** +10.06% (approximately ₹5.30 lakh).
- **US:** −8.43% (approximately ₹3.82 lakh).

By channel:
- **Marketplace:** +64.69%, from ₹36.28 lakh to ₹59.76 lakh.
- **Web:** +9.03%, from ₹154.36 lakh to ₹168.29 lakh.

Marketplace contributed the larger share of incremental channel revenue. The US decline warrants investigation by channel, product mix and customer segment.

## 3. Product returns — categories, products and timing

Equipment had the highest category Return Rate at **10.55%** and generated **₹8,61,615.98**, approximately **66.25% of total FY26 refunds**.

Products requiring investigation:
- Moka Pot 6-cup: **16.77%** Return Rate.
- Burr Grinder Pro: **16.54%** Return Rate.

The first major Equipment return-rate spike occurred in **May 2025 (27.45%)**, compared with 2.16% in April. Another elevated period occurred in November–December 2025 (15.17% and 18.63%). The rate remained around 9% during January–March 2026.

Changed mind was the largest Equipment refund reason (₹2,93,172.82). Defective burr misalignment accounted for another **₹1,85,756.14** and deserves a focused quality review.

These are financial return-rate signals, not proof of product defects. Return Rate is defined as refunds divided by Net Sales.

## 4. Reconciliation with Marketing's FY26 figure

Marketing reported **₹1,40,30,048**, compared with this analysis's Net Revenue of **₹2,28,05,063.68** — a difference of **₹87,75,015.68**.

Three reconciliation areas should be investigated before attributing the difference:

1. **Metric definition:** Confirm whether Marketing reports gross sales, net sales or Net Revenue after refunds, discounts and other adjustments.
2. **Reporting scope:** Confirm whether both reports include web and marketplace orders, the same order statuses, regions, channels and reporting dates.
3. **Currency and data treatment:** Confirm exchange-rate conventions, transaction-date treatment, exclusions and treatment of records with missing or suspicious FX rates.

The available evidence does not yet quantify how much of the ₹87.75 lakh difference is attributable to each item. A transaction-level reconciliation against Marketing's source and filters is required.

## Data quality, confidence and recommended actions

The reporting model uses validated order-line sales and separately aggregated refunds, avoiding join fanout. It includes 36 FY26 sales lines that could not be converted to INR; these are flagged and excluded from INR revenue. No FY26 refunds remained unconverted in the reporting query. Internal test accounts and invalid sales lines were excluded.

**Confidence:** High for the reconciled SQL totals, regional target comparison and reported trends within the defined reporting rules. Moderate for product-level return signals. The Marketing reconciliation remains unresolved.

**Recommended actions:** Investigate Equipment returns, prioritise Moka Pot and Burr Grinder Pro, review US performance, and obtain Marketing's calculation rules and transaction-level data to reconcile the reported revenue difference.