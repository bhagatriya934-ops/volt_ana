import duckdb

con = duckdb.connect()

query = """
SELECT
    manufacturing_lot,

    supplier,

    COUNT(*) AS total_batteries,

    COUNT(*) FILTER (
        WHERE retired_date IS NOT NULL
    ) AS retired_batteries,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE retired_date IS NOT NULL
        ) / COUNT(*),
        2
    ) AS retirement_percentage,

    ROUND(AVG(current_soh_pct), 2) AS average_current_soh

FROM read_csv_auto('data/raw/batteries.csv')

GROUP BY manufacturing_lot, supplier

ORDER BY retirement_percentage DESC, total_batteries DESC
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/retirement_lot_analysis.csv",
    index=False
)

print(result.to_string(index=False))

con.close()