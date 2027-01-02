import duckdb

con = duckdb.connect()

query = """
WITH monthly_active AS (
    SELECT DISTINCT
        rider_id,
        DATE_TRUNC('month', CAST(event_ts AS DATE)) AS activity_month
    FROM read_csv_auto('data/raw/swap_events.csv')
    WHERE event_type = 'swap_completed'
),

retention AS (
    SELECT
        a.activity_month,
        COUNT(DISTINCT a.rider_id) AS active_riders,

        COUNT(DISTINCT b.rider_id) AS retained_riders

    FROM monthly_active a

    LEFT JOIN monthly_active b
        ON a.rider_id = b.rider_id
        AND b.activity_month =
            a.activity_month + INTERVAL '1 month'

    GROUP BY a.activity_month
)

SELECT
    STRFTIME(activity_month, '%Y-%m') AS month,
    active_riders,
    retained_riders,

    ROUND(
        100.0 * retained_riders /
        NULLIF(active_riders, 0), 2
    ) AS retention_percentage

FROM retention
ORDER BY activity_month
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

result.to_csv(
    'reports/monthly_rider_retention.csv',
    index=False
)

con.close()