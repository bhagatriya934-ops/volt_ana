
import duckdb
from pathlib import Path

swap_file = Path(
    "data/raw/swap_events.csv"
).resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    EXTRACT(HOUR FROM event_ts) AS event_hour,

    COUNT(*) AS total_swap_events,

    COUNT(*) FILTER (
        WHERE event_type = 'failed_no_charged_battery'
    ) AS battery_failure_events,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE event_type = 'failed_no_charged_battery'
        ) / COUNT(*),
        2
    ) AS battery_failure_percentage

FROM read_csv_auto('{swap_file}')

GROUP BY event_hour

ORDER BY event_hour
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
