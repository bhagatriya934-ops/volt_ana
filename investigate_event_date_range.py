import duckdb

con = duckdb.connect()

query = """
SELECT
    MIN(event_ts) AS earliest_event,
    MAX(event_ts) AS latest_event,
    COUNT(*) AS total_events,
    COUNT(*) FILTER (
        WHERE event_type = 'swap_completed'
    ) AS completed_swaps
FROM read_csv_auto('data/raw/swap_events.csv')
"""

result = con.execute(query).fetchdf()
print(result.to_string(index=False))

print("\\nMonthly event coverage:")

monthly = con.execute("""
SELECT
    STRFTIME(CAST(event_ts AS DATE), '%Y-%m') AS event_month,
    COUNT(*) AS total_events,
    COUNT(*) FILTER (
        WHERE event_type = 'swap_completed'
    ) AS completed_swaps
FROM read_csv_auto('data/raw/swap_events.csv')
GROUP BY event_month
ORDER BY event_month
""").fetchdf()

print(monthly.to_string(index=False))

con.close()