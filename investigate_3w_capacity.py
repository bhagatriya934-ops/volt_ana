
import duckdb
from pathlib import Path

# 1. Define dataset paths
status_file = Path(
    "data/raw/station_hourly_status.csv"
).resolve().as_posix()

stations_file = Path(
    "data/raw/stations.csv"
).resolve().as_posix()

# 2. Connect to DuckDB
con = duckdb.connect()

# 3. SQL query: Compare missing readings by 3W capacity
query = f"""
SELECT
    s.slots_3w,
    COUNT(*) AS total_records,
    COUNT(h.charged_3w_min) AS available_readings,
    COUNT(*) - COUNT(h.charged_3w_min) AS missing_readings,
    ROUND(
        100.0 * (COUNT(*) - COUNT(h.charged_3w_min))
        / COUNT(*),
        2
    ) AS missing_percentage
FROM read_csv_auto('{stations_file}') s
JOIN read_csv_auto('{status_file}') h
    ON s.station_id = h.station_id
GROUP BY s.slots_3w
ORDER BY s.slots_3w
"""

# 4. Execute query
result = con.execute(query).fetchdf()

# 5. Display results
print(result.to_string(index=False))

# 6. Close connection
con.close()
