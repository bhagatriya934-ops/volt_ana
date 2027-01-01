import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()
stations_file = Path("data/raw/stations.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    s.city,
    e.event_type,
    COUNT(*) AS total_events,
    ROUND(
        100.0 * COUNT(*) /
        SUM(COUNT(*)) OVER (PARTITION BY s.city),
        2
    ) AS percentage_of_city_events
FROM read_csv_auto('{swap_file}') e
JOIN read_csv_auto('{stations_file}') s
    ON e.station_id = s.station_id
WHERE e.event_type != 'swap_completed'
GROUP BY s.city, e.event_type
ORDER BY s.city, total_events DESC
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/city_failure_reasons.csv",
    index=False
)

print(result.to_string(index=False))

con.close()