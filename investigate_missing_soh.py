import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    event_type,

    COUNT(*) AS total_events,

    COUNT(*) FILTER (
        WHERE soh_in_pct IS NULL
    ) AS missing_soh,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE soh_in_pct IS NULL
        ) / COUNT(*),
        2
    ) AS missing_soh_percentage

FROM read_csv_auto('{swap_file}')
GROUP BY event_type
ORDER BY total_events DESC
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/missing_soh_by_event_type.csv",
    index=False
)

print(result.to_string(index=False))

con.close()