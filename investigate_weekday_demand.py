import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    CASE
        WHEN DAYOFWEEK(event_ts) IN (0, 6)
        THEN 'Weekend'
        ELSE 'Weekday'
    END AS day_type,

    COUNT(*) AS total_events,

    COUNT(*) FILTER (
        WHERE event_type = 'swap_completed'
    ) AS completed_swaps,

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
GROUP BY day_type
ORDER BY day_type
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/weekday_demand.csv",
    index=False
)

print(result.to_string(index=False))

con.close()