import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()
status_file = Path("data/raw/station_hourly_status.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
WITH hourly_inventory AS (
    SELECT
        station_id,
        hour_start,
        charged_2w_min,
        charged_2w_avg,
        packs_charging
    FROM read_csv_auto('{status_file}')
),

swap_data AS (
    SELECT
        station_id,
        date_trunc('hour', event_ts) AS hour_start,
        event_type
    FROM read_csv_auto('{swap_file}')
)

SELECT
    CASE
        WHEN h.charged_2w_min IS NULL THEN 'Missing telemetry'
        WHEN h.charged_2w_min <= 2 THEN 'Very low (0-2)'
        WHEN h.charged_2w_min <= 5 THEN 'Low (3-5)'
        WHEN h.charged_2w_min <= 10 THEN 'Moderate (6-10)'
        ELSE 'High (above 10)'
    END AS battery_availability,
    COUNT(*) AS total_events,
    COUNT(*) FILTER (
        WHERE e.event_type != 'swap_completed'
    ) AS unsuccessful_events,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE e.event_type != 'swap_completed'
        ) / COUNT(*),
        2
    ) AS failure_percentage
FROM swap_data e
JOIN hourly_inventory h
    ON e.station_id = h.station_id
    AND e.hour_start = h.hour_start
GROUP BY battery_availability
ORDER BY total_events DESC
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/battery_availability_failures.csv",
    index=False
)

print(result.to_string(index=False))

con.close()