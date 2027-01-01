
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

    SUM(COALESCE(outage_minutes, 0))
        AS total_outage_minutes,

    COUNT(*) FILTER (
        WHERE outage_minutes > 0
    ) AS hours_with_outages,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE outage_minutes > 0
        ) / COUNT(*),
        2
    ) AS outage_hour_percentage

FROM read_csv_auto('{status_file}')
GROUP BY station_id
ORDER BY total_outage_minutes DESC
LIMIT 20
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
