import duckdb

con = duckdb.connect()

query = """
SELECT
    CASE
        WHEN date_diff('month', manufacture_date,
            COALESCE(retired_date, DATE '2025-06-30')) < 6
            THEN 'Under 6 months'

        WHEN date_diff('month', manufacture_date,
            COALESCE(retired_date, DATE '2025-06-30')) < 12
            THEN '6-12 months'

        WHEN date_diff('month', manufacture_date,
            COALESCE(retired_date, DATE '2025-06-30')) < 18
            THEN '12-18 months'

        ELSE '18+ months'
    END AS battery_age_group,

    COUNT(*) AS total_batteries,

    ROUND(AVG(current_soh_pct), 2) AS average_current_soh,

    COUNT(*) FILTER (
        WHERE retired_date IS NOT NULL
    ) AS retired_batteries

FROM read_csv_auto('data/raw/batteries.csv')

GROUP BY battery_age_group

ORDER BY battery_age_group
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/battery_age_analysis.csv",
    index=False
)

print(result.to_string(index=False))

con.close()
