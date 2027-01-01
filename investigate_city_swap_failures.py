import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()
stations_file = Path("data/raw/stations.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    s.city,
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
FROM read_csv_auto('{swap_file}') e
JOIN read_csv_auto('{stations_file}') s
    ON e.station_id = s.station_id
GROUP BY s.city
ORDER BY failure_percentage DESC
"""

result = con.execute(query).fetchdf()

result.to_csv("reports/city_swap_failures.csv", index=False)

print(result.to_string(index=False))

con.close()