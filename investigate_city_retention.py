
import duckdb

con = duckdb.connect()

query = """
WITH monthly_active AS (
    SELECT DISTINCT
        e.rider_id,

        CASE
            WHEN UPPER(TRIM(r.home_city)) IN ('MUM', 'MUMBAI', 'BOMBAY')
                THEN 'Mumbai'
            WHEN UPPER(TRIM(r.home_city)) IN ('PUN', 'PUNE')
                THEN 'Pune'
            WHEN UPPER(TRIM(r.home_city)) IN ('BENGALURU', 'BANGALORE', 'BLR')
                THEN 'Bengaluru'
            WHEN UPPER(TRIM(r.home_city)) IN ('JAI', 'JAIPUR')
                THEN 'Jaipur'
            WHEN UPPER(TRIM(r.home_city)) IN ('HYD', 'HYDERABAD')
                THEN 'Hyderabad'
            WHEN UPPER(TRIM(r.home_city)) IN ('DELHI', 'DELHI NCR', 'NEW DELHI', 'GURGAON')
                THEN 'Delhi NCR'
            ELSE TRIM(r.home_city)
        END AS city,

        DATE_TRUNC('month', CAST(e.event_ts AS DATE)) AS activity_month

    FROM read_csv_auto('data/raw/swap_events.csv') e

    JOIN read_csv_auto('data/raw/riders.csv') r
        ON e.rider_id = r.rider_id

    WHERE e.event_type = 'swap_completed'
),

retention AS (
    SELECT
        a.city,
        a.activity_month,

        COUNT(DISTINCT a.rider_id) AS active_riders,

        COUNT(DISTINCT b.rider_id) AS retained_riders

    FROM monthly_active a

    LEFT JOIN monthly_active b
        ON a.rider_id = b.rider_id
        AND a.city = b.city
        AND b.activity_month =
            a.activity_month + INTERVAL '1 month'

    GROUP BY a.city, a.activity_month
)

SELECT
    city,

    SUM(active_riders) AS monthly_active_rider_total,

    SUM(retained_riders) AS monthly_retained_rider_total,

    ROUND(
        100.0 * SUM(retained_riders) /
        NULLIF(SUM(active_riders), 0),
        2
    ) AS retention_percentage

FROM retention

WHERE activity_month < DATE '2025-06-01'

GROUP BY city

ORDER BY retention_percentage DESC
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

result.to_csv(
    'reports/city_rider_retention.csv',
    index=False
)

con.close()
