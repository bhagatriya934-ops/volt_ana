
import duckdb
from pathlib import Path

DATA_FOLDER = Path("data/raw")

# Connect to DuckDB
con = duckdb.connect()

# Find all CSV files
files = list(DATA_FOLDER.glob("*.csv"))

for file in files:
    print("\n" + "=" * 60)
    print("DATASET:", file.name)
    print("=" * 60)

    # Read the CSV structure
    result = con.execute(
        f"DESCRIBE SELECT * FROM read_csv_auto('{file.as_posix()}')"
    ).fetchdf()

    print(result.to_string(index=False))

con.close()
import duckdb

con = duckdb.connect()

result = con.execute("""
    DESCRIBE
    SELECT *
    FROM read_csv_auto('data/raw/batteries.csv')
""").fetchdf()

print(result.to_string(index=False))

con.close()