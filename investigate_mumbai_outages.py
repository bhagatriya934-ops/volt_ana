
import duckdb
from pathlib import Path

status_file = Path(
    "data/raw/station_hourly_status.csv"
).resolve().as_posix()

stations_file = Path(
    "data/raw/stations.csv"
).resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    s.station_id,
    s.zone,
    s.location_type,
    s.host_type,
    s.charger_generation,
    s.slots_2w,
    s.slots_3w,

    COUNT(*) AS total_records,

    SUM(COALESCE(h.outage_minutes, 0))
        AS total_outage_minutes,

    COUNT(*) FILTER (
        WHERE h.outage_minutes > 0
    ) AS hours_with_outages

FROM read_csv_auto('{status_file}') h

JOIN read_csv_auto('{stations_file}') s
    ON h.station_id = s.station_id

WHERE s.city = 'Mumbai'

GROUP BY
    s.station_id,
    s.zone,
    s.location_type,
    s.host_type,
    s.charger_generation,
    s.slots_2w,
    s.slots_3w

ORDER BY total_outage_minutes DESC
"""

result = con.execute(query).fetchdf()
print(result.to_string(index=False))

con.close()
