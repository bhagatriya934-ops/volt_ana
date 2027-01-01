import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    station_id,
    COUNT(*) AS total_attempts,
    COUNT(*) FILTER (
        WHERE event_type != 'swap_completed'
    ) AS unsuccessful_events,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE event_type != 'swap_completed'
        ) / COUNT(*),
        2
    ) AS failure_percentage
FROM read_csv_auto('{swap_file}')
GROUP BY station_id
HAVING COUNT(*) >= 100
ORDER BY failure_percentage DESC
LIMIT 20
"""

result = con.execute(query).fetchdf()

result.to_csv("reports/station_swap_failures.csv", index=False)

print(result.to_string(index=False))

con.close()