import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

# query = f"""
# SELECT
#     event_type,
#     COUNT(*) AS total_records
# FROM read_csv_auto('{swap_file}')
# GROUP BY event_type
# ORDER BY total_records DESC
# """
query = f"""
SELECT
    event_type,
    COUNT(*) AS total_records,
    ROUND(
        100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
        2
    ) AS percentage
FROM read_csv_auto('{swap_file}')
GROUP BY event_type
ORDER BY total_records DESC
"""

result = con.execute(query).fetchdf()

result.to_csv("reports/swap_event_summary.csv", index=False)

print(result.to_string(index=False))

con.close()