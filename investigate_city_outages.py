
import duckdb
from pathlib import Path

status_file = Path(
    "data/raw/station_hourly_status.csv"
).resolve().as_posix()

stations_file = Path(
    "data/raw/stations.csv"
).resolve().as_posix()

con = duckdb.connect()

# query = f"""
# SELECT
#     s.city,
#     COUNT(DISTINCT h.station_id) AS station_count,
#     COUNT(*) AS total_records,

#     SUM(COALESCE(h.outage_minutes, 0))
#         AS total_outage_minutes,

#     ROUND(
#         SUM(COALESCE(h.outage_minutes, 0))
#         / COUNT(DISTINCT h.station_id),
#         2
#     ) AS avg_outage_minutes_per_station,

#     COUNT(*) FILTER (
#         WHERE h.outage_minutes > 0
#     ) AS hours_with_outages

# FROM read_csv_auto('{status_file}') h

# JOIN read_csv_auto('{stations_file}') s
#     ON h.station_id = s.station_id

# GROUP BY s.city
# ORDER BY avg_outage_minutes_per_station DESC
# """

query = f"""
SELECT
    s.city,
    COUNT(DISTINCT s.station_id) AS station_count,
    COUNT(*) AS total_station_hours,

    SUM(COALESCE(h.outage_minutes, 0))
        AS total_outage_minutes,

    ROUND(
        1000.0 * SUM(COALESCE(h.outage_minutes, 0))
        / COUNT(*),
        2
    ) AS outage_minutes_per_1000_station_hours,

    COUNT(*) FILTER (
        WHERE h.outage_minutes > 0
    ) AS station_hours_with_outages

FROM read_csv_auto('{status_file}') h
JOIN read_csv_auto('{stations_file}') s
    ON h.station_id = s.station_id

GROUP BY s.city
ORDER BY outage_minutes_per_1000_station_hours DESC
"""


result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
