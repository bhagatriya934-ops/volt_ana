
import duckdb

con = duckdb.connect()

query = """
WITH monthly_active AS (
    SELECT DISTINCT
        e.rider_id,
        r.vehicle_class,
        DATE_TRUNC('month', CAST(e.event_ts AS DATE)) AS activity_month

    FROM read_csv_auto('data/raw/swap_events.csv') e

    JOIN read_csv_auto('data/raw/riders.csv') r
        ON e.rider_id = r.rider_id

    WHERE e.event_type = 'swap_completed'
),

retention AS (
    SELECT
        a.vehicle_class,
        a.activity_month,

        COUNT(DISTINCT a.rider_id) AS active_riders,
        COUNT(DISTINCT b.rider_id) AS retained_riders

    FROM monthly_active a

    LEFT JOIN monthly_active b
        ON a.rider_id = b.rider_id
        AND a.vehicle_class = b.vehicle_class
        AND b.activity_month =
            a.activity_month + INTERVAL '1 month'

    GROUP BY a.vehicle_class, a.activity_month
)

SELECT
    vehicle_class,

    SUM(active_riders) AS monthly_active_rider_total,

    SUM(retained_riders) AS monthly_retained_rider_total,

    ROUND(
        100.0 * SUM(retained_riders) /
        NULLIF(SUM(active_riders), 0),
        2
    ) AS retention_percentage

FROM retention

WHERE activity_month < DATE '2025-06-01'

GROUP BY vehicle_class

ORDER BY retention_percentage DESC
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

result.to_csv(
    'reports/vehicle_rider_retention.csv',
    index=False
)

con.close()
