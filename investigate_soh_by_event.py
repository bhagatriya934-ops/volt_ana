import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    event_type,

    CASE
        WHEN soh_in_pct < 60 THEN 'Below 60%'
        WHEN soh_in_pct < 70 THEN '60-69%'
        WHEN soh_in_pct < 80 THEN '70-79%'
        WHEN soh_in_pct < 90 THEN '80-89%'
        WHEN soh_in_pct >= 90 THEN '90% and above'
        ELSE 'Missing SOH'
    END AS soh_group,

    COUNT(*) AS total_events

FROM read_csv_auto('{swap_file}')

GROUP BY event_type, soh_group

ORDER BY event_type, soh_group
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/soh_by_event_type.csv",
    index=False
)

print(result.to_string(index=False))

con.close()