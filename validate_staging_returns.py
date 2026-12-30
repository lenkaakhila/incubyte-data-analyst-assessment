
import duckdb
from pathlib import Path

project_folder = Path(__file__).parent
database_path = project_folder / "database" / "brewcraft.duckdb"

connection = duckdb.connect(str(database_path), read_only=True)

print("=" * 65)
print("STAGING RETURNS VALIDATION")
print("=" * 65)

count = connection.execute("""
    SELECT COUNT(*) FROM stg.returns
""").fetchone()[0]

print(f"\nTotal staging returns: {count:,}")

print("\nSOURCE SYSTEM COUNTS")
print("-" * 65)

source_counts = connection.execute("""
    SELECT source_system, COUNT(*) AS return_count
    FROM stg.returns
    GROUP BY source_system
    ORDER BY source_system
""").df()

print(source_counts.to_string(index=False))

print("\nRETURN QUALITY STATUS")
print("-" * 65)

quality_counts = connection.execute("""
    SELECT return_quality_status, COUNT(*) AS return_count
    FROM stg.returns
    GROUP BY return_quality_status
    ORDER BY return_quality_status
""").df()

print(quality_counts.to_string(index=False))

print("\nRETURN REASONS")
print("-" * 65)

reason_counts = connection.execute("""
    SELECT return_reason, COUNT(*) AS return_count
    FROM stg.returns
    GROUP BY return_reason
    ORDER BY return_count DESC
""").df()

print(reason_counts.to_string(index=False))

print("\nREFUND TOTALS BY CURRENCY")
print("-" * 65)

refund_totals = connection.execute("""
    SELECT
        currency,
        COUNT(*) AS return_count,
        SUM(refund_amount) AS total_refunds
    FROM stg.returns
    GROUP BY currency
    ORDER BY currency
""").df()

print(refund_totals.to_string(index=False))

print("\nDUPLICATE RETURN ID CHECK")
print("-" * 65)

duplicates = connection.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT return_id
        FROM stg.returns
        GROUP BY return_id
        HAVING COUNT(*) > 1
    )
""").fetchone()[0]

print(f"Duplicate return IDs: {duplicates:,}")

print("\nVALIDATION COMPLETED")
print("=" * 65)

connection.close()
