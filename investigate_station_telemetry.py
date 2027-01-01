
import duckdb
from pathlib import Path

status_file = Path(
    "data/raw/station_hourly_status.csv"
).resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    station_id,
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE telemetry_status = 'missing'
    ) AS missing_telemetry_records,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE telemetry_status = 'missing'
        ) / COUNT(*),
        2
    ) AS missing_telemetry_percentage,

    SUM(outage_minutes) AS total_outage_minutes

FROM read_csv_auto('{status_file}')
GROUP BY station_id
ORDER BY missing_telemetry_percentage DESC
LIMIT 20
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
