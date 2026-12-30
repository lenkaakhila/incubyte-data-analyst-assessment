
import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
file_path = project_folder / "data_quality_log.csv"

df = pd.read_csv(file_path)

print("=" * 60)
print("DATA QUALITY LOG VALIDATION")
print("=" * 60)

print("\nTotal issue records:", len(df))
print("\nColumns:")
print(df.columns.tolist())

print("\nMissing values by column:")
print(df.isnull().sum().to_string())

print("\nDuplicate complete rows:", df.duplicated().sum())

print("\nIssues by file:")
print(df["file"].value_counts().to_string())

print("\nData-quality log preview:")
print(df.head(5).to_string(index=False))

expected_columns = [
    "file",
    "column",
    "issue",
    "affected_rows",
    "how_found",
    "decision",
    "likely_impact"
]

print("\nColumn structure correct:",
      df.columns.tolist() == expected_columns)

print("\nValidation completed.")
