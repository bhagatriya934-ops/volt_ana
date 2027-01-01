
import duckdb
from pathlib import Path

file_path = Path("data/raw/station_hourly_status.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    station_id,
    COUNT(*) AS total_records,
    COUNT(charged_3w_min) AS available_readings,
    COUNT(*) - COUNT(charged_3w_min) AS missing_readings,
    ROUND(
        100.0 * (COUNT(*) - COUNT(charged_3w_min)) / COUNT(*),
        2
    ) AS missing_percentage
FROM read_csv_auto('{file_path}')
GROUP BY station_id
ORDER BY missing_percentage DESC
LIMIT 15
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()

