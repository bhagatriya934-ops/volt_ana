import duckdb

con = duckdb.connect()

query = """
WITH rider_swaps AS (
    SELECT
        r.rider_id,
        r.signup_date,

        COUNT(*) FILTER (
            WHERE s.event_type = 'swap_completed'
            AND s.event_ts >= r.signup_date
            AND s.event_ts < r.signup_date + INTERVAL 30 DAYS
        ) AS swaps_first_30_days

    FROM read_csv_auto('data/raw/riders.csv') r

    LEFT JOIN read_csv_auto('data/raw/swap_events.csv') s
        ON r.rider_id = s.rider_id

    GROUP BY r.rider_id, r.signup_date
)

SELECT
    STRFTIME(signup_date, '%Y-%m') AS signup_month,

    COUNT(*) AS registered_riders,

    COUNT(*) FILTER (
        WHERE swaps_first_30_days > 0
    ) AS activated_within_30_days,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE swaps_first_30_days > 0
        ) / COUNT(*),
        2
    ) AS activation_percentage,

    ROUND(
        AVG(swaps_first_30_days), 2
    ) AS average_first_30_day_swaps

FROM rider_swaps

GROUP BY signup_month

ORDER BY signup_month
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

result.to_csv(
    'reports/30day_engagement_analysis.csv',
    index=False
)

con.close()