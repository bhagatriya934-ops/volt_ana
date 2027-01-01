import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    CASE
        WHEN soh_in_pct IS NULL THEN 'Missing SOH'
        WHEN soh_in_pct < 60 THEN 'Below 60%'
        WHEN soh_in_pct < 70 THEN '60-69%'
        WHEN soh_in_pct < 80 THEN '70-79%'
        WHEN soh_in_pct < 90 THEN '80-89%'
        ELSE '90% and above'
    END AS battery_health_group,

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
GROUP BY battery_health_group
ORDER BY battery_health_group
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/battery_health_failures.csv",
    index=False
)

print(result.to_string(index=False))

con.close()