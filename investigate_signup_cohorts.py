import duckdb

con = duckdb.connect()

query = """
WITH rider_activity AS (
    SELECT
        rider_id,
        COUNT(*) FILTER (
            WHERE event_type = 'swap_completed'
        ) AS completed_swaps
    FROM read_csv_auto('data/raw/swap_events.csv')
    GROUP BY rider_id
)

SELECT
    STRFTIME(r.signup_date, '%Y-%m') AS signup_month,

    COUNT(*) AS registered_riders,

    COUNT(*) FILTER (
        WHERE COALESCE(a.completed_swaps, 0) > 0
    ) AS riders_with_completed_swaps,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE COALESCE(a.completed_swaps, 0) > 0
        ) / COUNT(*),
        2
    ) AS activation_percentage,

    ROUND(
        AVG(COALESCE(a.completed_swaps, 0)), 2
    ) AS average_completed_swaps

FROM read_csv_auto('data/raw/riders.csv') r

LEFT JOIN rider_activity a
    ON r.rider_id = a.rider_id

GROUP BY signup_month
ORDER BY signup_month
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

result.to_csv(
    'reports/signup_cohort_analysis.csv',
    index=False
)

con.close()