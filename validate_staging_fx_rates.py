import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 60)
print("STAGING FX RATES VALIDATION")
print("=" * 60)

# 1. Total records
print("\nTotal FX records:")
print(connection.execute("""
    SELECT COUNT(*) FROM stg.fx_rates
""").fetchone()[0])

# 2. Quality status
print("\nFX quality status:")
print(connection.execute("""
    SELECT fx_quality_status, COUNT(*)
    FROM stg.fx_rates
    GROUP BY fx_quality_status
    ORDER BY fx_quality_status
""").fetchdf().to_string(index=False))

# 3. Currency combinations
print("\nCurrency combinations:")
print(connection.execute("""
    SELECT from_currency, to_currency, COUNT(*) AS records
    FROM stg.fx_rates
    GROUP BY from_currency, to_currency
    ORDER BY from_currency
""").fetchdf().to_string(index=False))

# 4. Invalid and suspicious rates
print("\nInvalid and suspicious rates:")
print(connection.execute("""
    SELECT rate_date, from_currency, rate, published_at,
           fx_quality_status
    FROM stg.fx_rates
    WHERE fx_quality_status <> 'VALID'
    ORDER BY from_currency, rate_date
""").fetchdf().to_string(index=False))

# 5. Multiple publications for same date/currency
print("\nMultiple publications per date and currency:")
print(connection.execute("""
    SELECT rate_date, from_currency, COUNT(*) AS publications
    FROM stg.fx_rates
    GROUP BY rate_date, from_currency
    HAVING COUNT(*) > 1
    ORDER BY rate_date, from_currency
""").fetchdf().to_string(index=False))

connection.close()

print("\nFX STAGING VALIDATION COMPLETED")