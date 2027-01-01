import duckdb

con = duckdb.connect()

battery_file = 'data/raw/batteries.csv'

query = f"""
SELECT
    COUNT(*) AS total_batteries,

    COUNT(*) FILTER (
        WHERE retired_date IS NULL
    ) AS active_batteries,

    COUNT(*) FILTER (
        WHERE retired_date IS NOT NULL
    ) AS retired_batteries,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE retired_date IS NOT NULL
        ) / COUNT(*),
        2
    ) AS retirement_percentage

FROM read_csv_auto('{battery_file}')
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()