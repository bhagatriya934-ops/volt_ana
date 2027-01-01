import duckdb
from pathlib import Path

swap_file = Path("data/raw/swap_events.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    s.city,

    CASE
        WHEN e.soh_in_pct < 60 THEN 'Below 60%'
        WHEN e.soh_in_pct < 70 THEN '60-69%'
        WHEN e.soh_in_pct < 80 THEN '70-79%'
        WHEN e.soh_in_pct < 90 THEN '80-89%'
        ELSE '90% and above'
    END AS soh_group,

    COUNT(*) AS total_events,

    COUNT(*) FILTER (
        WHERE e.event_type != 'swap_completed'
    ) AS unsuccessful_events,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE e.event_type != 'swap_completed'
        ) / COUNT(*),
        2
    ) AS failure_percentage

FROM read_csv_auto('{swap_file}') e

JOIN read_csv_auto('data/raw/stations.csv') s
    ON e.station_id = s.station_id

WHERE e.soh_in_pct IS NOT NULL
  AND e.event_type IN (
      'swap_completed',
      'failed_no_charged_battery',
      'abandoned_queue'
  )

GROUP BY s.city, soh_group

ORDER BY s.city, soh_group
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/city_soh_analysis.csv",
    index=False
)

print(result.to_string(index=False))

con.close()