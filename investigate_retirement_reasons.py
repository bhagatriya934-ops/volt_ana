import duckdb

con = duckdb.connect()

query = """
SELECT
    COALESCE(retirement_reason, 'Not retired / missing') AS retirement_reason,
    COUNT(*) AS battery_count

FROM read_csv_auto('data/raw/batteries.csv')

GROUP BY retirement_reason

ORDER BY battery_count DESC
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/battery_retirement_reasons.csv",
    index=False
)

print(result.to_string(index=False))

con.close()