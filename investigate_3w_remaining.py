
import duckdb
from pathlib import Path

status_file = Path(
    "data/raw/station_hourly_status.csv"
).resolve().as_posix()

stations_file = Path(
    "data/raw/stations.csv"
).resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    h.telemetry_status,
    s.slots_3w,
    COUNT(*) AS total_records,
    COUNT(h.charged_3w_min) AS available_readings,
    COUNT(*) - COUNT(h.charged_3w_min) AS missing_readings,
    ROUND(
        100.0 * (COUNT(*) - COUNT(h.charged_3w_min))
        / COUNT(*),
        2
    ) AS missing_percentage
FROM read_csv_auto('{status_file}') h
JOIN read_csv_auto('{stations_file}') s
    ON h.station_id = s.station_id
WHERE s.slots_3w > 0
GROUP BY h.telemetry_status, s.slots_3w
ORDER BY h.telemetry_status, s.slots_3w
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
