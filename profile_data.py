
from pathlib import Path
import pandas as pd

# Locate the raw data folder
project_folder = Path(__file__).resolve().parent
raw_folder = project_folder / "data" / "raw" / "Brewcraft_data_pack_DC"
print("Project folder:", project_folder)
print("Raw folder:", raw_folder)
print("Raw folder exists:", raw_folder.exists())

print("=" * 60)
print("BREWCRAFT DATA PROFILING")
print("=" * 60)
print("Files found in raw folder:", list(raw_folder.iterdir()) if raw_folder.exists() else "Folder not found")
if not raw_folder.exists():
    raise FileNotFoundError(f"Raw data folder not found: {raw_folder}")

# Inspect every CSV file
for file_path in sorted(raw_folder.glob("*.csv")):
    print("\n" + "=" * 60)
    print(f"FILE: {file_path.name}")
    print("=" * 60)

    df = pd.read_csv(file_path, encoding="utf-8-sig", low_memory=False)

    print(f"Number of rows: {len(df):,}")
    print(f"Number of columns: {len(df.columns)}")

    print("\nColumn names and data types:")
    print(df.dtypes.to_string())

    print("\nMissing values by column:")
    missing = df.isnull().sum()
    print(missing[missing > 0].to_string() if missing.sum() else "No missing values")

    print(f"\nExact duplicate rows: {df.duplicated().sum():,}")

# Inspect the Excel workbook and every worksheet
excel_files = sorted(raw_folder.glob("*.xlsx"))

for file_path in excel_files:
    print("\n" + "=" * 60)
    print(f"EXCEL FILE: {file_path.name}")
    print("=" * 60)

    sheets = pd.read_excel(
    file_path,
    sheet_name=None,
    header=None
)
    for sheet_name, df in sheets.items():
        print(f"\nWorksheet: {sheet_name}")
        print(f"Number of rows: {len(df):,}")
        print(f"Number of columns: {len(df.columns)}")
        print("\nFirst 8 rows of worksheet:")
        print(df.head(8).to_string(index=False, header=False))
        print("Column names:")
        print(df.columns.tolist())

        print("Missing values:")
        missing = df.isnull().sum()
        print(missing[missing > 0].to_string() if missing.sum() else "No missing values")

print("\n" + "=" * 60)
print("INITIAL PROFILING COMPLETED")
print("=" * 60)
