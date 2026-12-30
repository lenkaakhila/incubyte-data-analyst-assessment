
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
raw = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"

web = pd.read_csv(raw / "orders_web.csv")
marketplace = pd.read_csv(raw / "orders_marketplace.csv")

# Parse web timestamps as UTC, then convert to Indian reporting time
web["reporting_date"] = (
    pd.to_datetime(web["order_ts"], utc=True, errors="coerce")
    .dt.tz_convert("Asia/Kolkata")
    .dt.date
)

# Marketplace dates are already India-local dates
marketplace["reporting_date"] = pd.to_datetime(
    marketplace["OrderDate"],
    format="mixed",
    dayfirst=True,
    errors="coerce"
).dt.date

print("=" * 60)
print("REPORTING PERIOD PROFILE")
print("=" * 60)

for name, df in [("WEB", web), ("MARKETPLACE", marketplace)]:
    print(f"\n{name} ORDERS")
    print("-" * 40)

    print("Total raw rows:", len(df))
    print("Missing/unparseable reporting dates:",
          df["reporting_date"].isna().sum())

    dated = df[df["reporting_date"].notna()].copy()

    print("Earliest reporting date:", dated["reporting_date"].min())
    print("Latest reporting date:", dated["reporting_date"].max())

    dated["financial_year"] = pd.to_datetime(
        dated["reporting_date"].astype(str)
    ).dt.year

    dated["financial_year"] = dated["financial_year"].where(
        pd.to_datetime(dated["reporting_date"].astype(str)).dt.month >= 4,
        dated["financial_year"] - 1
    )

    print("\nFinancial year counts:")
    print(
        dated["financial_year"]
        .value_counts()
        .sort_index()
        .to_string()
    )

    print("\nReporting period coverage:")
    print("FY25:", dated[
        (dated["reporting_date"] >= pd.to_datetime("2024-04-01").date()) &
        (dated["reporting_date"] <= pd.to_datetime("2025-03-31").date())
    ].shape[0])

    print("FY26:", dated[
        (dated["reporting_date"] >= pd.to_datetime("2025-04-01").date()) &
        (dated["reporting_date"] <= pd.to_datetime("2026-03-31").date())
    ].shape[0])

    print("Outside FY25 and FY26:", dated[
        (dated["reporting_date"] < pd.to_datetime("2024-04-01").date()) |
        (dated["reporting_date"] > pd.to_datetime("2026-03-31").date())
    ].shape[0])
