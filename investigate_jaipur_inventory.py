
import duckdb
from pathlib import Path

swap_file = Path(
    "data/raw/swap_events.csv"
).resolve().as_posix()

status_file = Path(
    "data/raw/station_hourly_status.csv"
).resolve().as_posix()

stations_file = Path(
    "data/raw/stations.csv"
).resolve().as_posix()

con = duckdb.connect()

query = f"""
WITH hourly_failures AS (
    SELECT
        station_id,
        DATE_TRUNC('hour', event_ts) AS event_hour,

        COUNT(*) AS total_attempts,

        COUNT(*) FILTER (
            WHERE event_type = 'failed_no_charged_battery'
        ) AS battery_failures

    FROM read_csv_auto('{swap_file}')

    GROUP BY station_id, event_hour
),

jaipur_data AS (
    SELECT
        f.station_id,
        f.event_hour,
        f.total_attempts,
        f.battery_failures,

        h.charged_2w_avg,
        h.charged_2w_min,
        h.packs_charging,
        h.telemetry_status

    FROM hourly_failures f

    JOIN read_csv_auto('{stations_file}') s
        ON f.station_id = s.station_id

    LEFT JOIN read_csv_auto('{status_file}') h
        ON f.station_id = h.station_id
        AND f.event_hour = h.hour_start

    WHERE s.city = 'Jaipur'
)

SELECT
    EXTRACT(HOUR FROM event_hour) AS event_hour,

    COUNT(*) AS station_hours,

    SUM(total_attempts) AS total_attempts,

    SUM(battery_failures) AS battery_failures,

    ROUND(
        100.0 * SUM(battery_failures)
        / SUM(total_attempts),
        2
    ) AS failure_percentage,

    ROUND(AVG(charged_2w_avg), 2) AS avg_charged_2w,

    ROUND(AVG(charged_2w_min), 2) AS avg_min_charged_2w,

    ROUND(AVG(packs_charging), 2) AS avg_packs_charging

FROM jaipur_data

GROUP BY event_hour

ORDER BY event_hour
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
