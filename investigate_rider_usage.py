import duckdb

con = duckdb.connect()

query = """
SELECT
    COUNT(DISTINCT r.rider_id) AS total_riders,

    COUNT(DISTINCT s.rider_id) AS riders_with_swap_records,

    COUNT(DISTINCT CASE
        WHEN s.event_type = 'swap_completed'
        THEN s.rider_id
    END) AS riders_with_completed_swaps,

    COUNT(DISTINCT CASE
        WHEN s.event_type != 'swap_completed'
        THEN s.rider_id
    END) AS riders_with_unsuccessful_events

FROM read_csv_auto('data/raw/riders.csv') r

LEFT JOIN read_csv_auto('data/raw/swap_events.csv') s
    ON r.rider_id = s.rider_id
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

result.to_csv(
    'reports/rider_usage_analysis.csv',
    index=False
)

con.close()