
import duckdb
from pathlib import Path

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

project_folder = Path(__file__).parent

database_path = (
    project_folder
    / "database"
    / "brewcraft.duckdb"
)

sql_file = (
    project_folder
    / "review"
    / "monthly_revenue_corrected.sql"
)

evidence_folder = project_folder / "evidence"

evidence_folder.mkdir(exist_ok=True)

output_file = (
    evidence_folder
    / "monthly_revenue_review_validation.txt"
)

# --------------------------------------------------
# EXECUTE CORRECTED SQL
# --------------------------------------------------

connection = duckdb.connect(str(database_path), read_only=True)

try:
    print("=" * 70)
    print("CORRECTED MONTHLY REVENUE QUERY VALIDATION")
    print("=" * 70)

    sql_code = sql_file.read_text(encoding="utf-8")

    result = connection.execute(sql_code).fetchdf()

    # --------------------------------------------------
    # MONTHLY RESULTS
    # --------------------------------------------------

    print("\nMONTHLY REVENUE RESULTS")
    print("-" * 70)

    print(result.to_string(index=False))

    print("\nTotal reporting rows:", len(result))

    # --------------------------------------------------
    # FY26 TOTALS
    # --------------------------------------------------

    totals = result[
        ["net_sales", "refunds", "net_revenue"]
    ].sum()

    print("\nFY26 TOTALS")
    print("-" * 70)

    for column, value in totals.items():
        print(f"{column}: ₹{value:,.6f}")

    # --------------------------------------------------
    # DATA QUALITY COUNTS
    # --------------------------------------------------

    unconverted_sales = int(
        result["unconverted_sales_lines"].sum()
    )

    unconverted_refunds = int(
        result["unconverted_refunds"].sum()
    )

    print("\nDATA QUALITY CHECKS")
    print("-" * 70)

    print("Unconverted sales lines:", unconverted_sales)
    print("Unconverted refunds:", unconverted_refunds)

    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------

    print("\nVALIDATION STATUS")
    print("-" * 70)

    if len(result) == 36:
        print("PASS: 36 monthly-region reporting rows returned.")
    else:
        print("CHECK: Expected 36 rows, received", len(result))

    if result["month"].isna().any():
        print("FAIL: Missing reporting month.")
    else:
        print("PASS: No missing reporting months.")

    if result["region"].isna().any():
        print("FAIL: Missing reporting region.")
    else:
        print("PASS: No missing reporting regions.")

    print("\nSQL query executed successfully!")

    # --------------------------------------------------
    # SAVE EVIDENCE
    # --------------------------------------------------

    with open(output_file, "w", encoding="utf-8") as file:

        file.write("CORRECTED MONTHLY REVENUE QUERY VALIDATION\n")
        file.write("=" * 70 + "\n\n")

        file.write("MONTHLY REVENUE RESULTS\n")
        file.write(result.to_string(index=False))

        file.write("\n\nFY26 TOTALS\n")

        for column, value in totals.items():
            file.write(f"{column}: ₹{value:,.6f}\n")

        file.write("\nDATA QUALITY CHECKS\n")
        file.write(
            f"Unconverted sales lines: {unconverted_sales}\n"
        )
        file.write(
            f"Unconverted refunds: {unconverted_refunds}\n"
        )

        file.write(f"\nTotal reporting rows: {len(result)}\n")

    print("\nEvidence saved successfully:")
    print(output_file)

except Exception as error:

    print("\nSQL execution failed.")
    print("Error:", error)

finally:

    connection.close()
