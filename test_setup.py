
import sys
import duckdb
import pandas as pd
import openpyxl

print("Python version:", sys.version)
print("DuckDB version:", duckdb.__version__)
print("Pandas version:", pd.__version__)
print("OpenPyXL version:", openpyxl.__version__)

# Test DuckDB using a database connection
connection = duckdb.connect()
result = connection.execute("SELECT 10 + 20 AS result").fetchone()

print("DuckDB test result:", result[0])
print("Environment setup successful!")

connection.close()
