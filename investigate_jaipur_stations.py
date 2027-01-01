
import duckdb
from pathlib import Path

swap_file = Path(
    "data/raw/swap_events.csv"
).resolve().as_posix()

stations_file = Path(
    "data/raw/stations.csv"
).resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    e.station_id,
    s.zone,
    s.location_type,

    COUNT(*) AS total_swap_events,

    COUNT(*) FILTER (
        WHERE e.event_type = 'failed_no_charged_battery'
    ) AS battery_failure_events,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE e.event_type = 'failed_no_charged_battery'
        ) / COUNT(*),
        2
    ) AS battery_failure_percentage

FROM read_csv_auto('{swap_file}') e

JOIN read_csv_auto('{stations_file}') s
    ON e.station_id = s.station_id

WHERE s.city = 'Jaipur'

GROUP BY
    e.station_id,
    s.zone,
    s.location_type

ORDER BY battery_failure_percentage DESC
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
