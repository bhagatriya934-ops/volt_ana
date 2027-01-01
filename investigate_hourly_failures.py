import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    EXTRACT(HOUR FROM event_ts) AS hour_of_day,
    COUNT(*) AS total_events,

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
GROUP BY hour_of_day
ORDER BY hour_of_day
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/hourly_failures.csv",
    index=False
)

print(result.to_string(index=False))

con.close()