import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    CASE
        WHEN queue_wait_sec IS NULL THEN 'Missing'
        WHEN queue_wait_sec <= 60 THEN '0-1 minute'
        WHEN queue_wait_sec <= 180 THEN '1-3 minutes'
        WHEN queue_wait_sec <= 300 THEN '3-5 minutes'
        WHEN queue_wait_sec <= 600 THEN '5-10 minutes'
        ELSE 'Above 10 minutes'
    END AS waiting_group,

    COUNT(*) AS total_events,

    COUNT(*) FILTER (
        WHERE event_type = 'abandoned_queue'
    ) AS abandoned_events,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE event_type = 'abandoned_queue'
        ) / COUNT(*),
        2
    ) AS abandonment_percentage

FROM read_csv_auto('{swap_file}')
GROUP BY waiting_group
ORDER BY waiting_group
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/queue_wait_analysis.csv",
    index=False
)

print(result.to_string(index=False))

con.close()