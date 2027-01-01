
import duckdb
from pathlib import Path

swap_file = Path(
    "data/raw/swap_events.csv"
).resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    event_type,
    COUNT(*) AS total_records

FROM read_csv_auto('{swap_file}')

GROUP BY event_type

ORDER BY total_records DESC
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
