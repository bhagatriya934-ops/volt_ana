import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    event_type,
    COUNT(*) AS total_events,
    ROUND(AVG(queue_wait_sec), 2) AS avg_wait_seconds,
    ROUND(
        MEDIAN(queue_wait_sec), 2
    ) AS median_wait_seconds,
    COUNT(queue_wait_sec) AS records_with_wait
FROM read_csv_auto('{swap_file}')
GROUP BY event_type
ORDER BY avg_wait_seconds DESC
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/wait_by_event.csv",
    index=False
)

print(result.to_string(index=False))

con.close()
