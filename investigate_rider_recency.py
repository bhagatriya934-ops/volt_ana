import duckdb

con = duckdb.connect()

query = """
WITH last_activity AS (
    SELECT
        rider_id,
        MAX(event_ts) AS last_completed_swap
    FROM read_csv_auto('data/raw/swap_events.csv')
    WHERE event_type = 'swap_completed'
    GROUP BY rider_id
)

SELECT
    CASE
        WHEN last_completed_swap IS NULL
            THEN 'Never completed a swap'
        WHEN last_completed_swap >= TIMESTAMP '2025-06-01'
            THEN 'Active in June 2025'
        WHEN last_completed_swap >= TIMESTAMP '2025-05-01'
            THEN 'Last active in May 2025'
        WHEN last_completed_swap >= TIMESTAMP '2025-04-01'
            THEN 'Last active in April 2025'
        ELSE 'Last active before April 2025'
    END AS activity_group,

    COUNT(*) AS rider_count

FROM read_csv_auto('data/raw/riders.csv') r

LEFT JOIN last_activity a
    ON r.rider_id = a.rider_id

GROUP BY activity_group

ORDER BY rider_count DESC
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

result.to_csv(
    'reports/rider_recency_analysis.csv',
    index=False
)

con.close()