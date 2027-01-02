import duckdb

con = duckdb.connect()

query = """
WITH first_swaps AS (
    SELECT
        rider_id,
        MIN(event_ts) AS first_swap_date
    FROM read_csv_auto('data/raw/swap_events.csv')
    WHERE event_type = 'swap_completed'
    GROUP BY rider_id
)

SELECT
    STRFTIME(r.signup_date, '%Y-%m') AS signup_month,

    COUNT(*) AS total_riders,

    COUNT(f.rider_id) AS riders_with_completed_swaps,

    COUNT(*) FILTER (
        WHERE f.first_swap_date < r.signup_date
    ) AS first_swap_before_signup,

    COUNT(*) FILTER (
        WHERE f.first_swap_date >= r.signup_date
    ) AS first_swap_after_signup,

    ROUND(
        AVG(
            DATE_DIFF(
                'day',
                r.signup_date,
                CAST(f.first_swap_date AS DATE)
            )
        ), 2
    ) AS average_days_to_first_swap

FROM read_csv_auto('data/raw/riders.csv') r

LEFT JOIN first_swaps f
    ON r.rider_id = f.rider_id

GROUP BY signup_month

ORDER BY signup_month
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

result.to_csv(
    'reports/signup_date_mismatch.csv',
    index=False
)

con.close()