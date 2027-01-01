import duckdb

con = duckdb.connect()

query = """
SELECT
    manufacturing_lot,
    supplier,
    COUNT(*) AS total_batteries,

    MIN(manufacture_date) AS earliest_manufacture,
    MAX(manufacture_date) AS latest_manufacture,

    MIN(commission_date) AS earliest_commission,
    MAX(commission_date) AS latest_commission,

    ROUND(AVG(initial_soh_pct), 2) AS average_initial_soh,
    ROUND(AVG(current_soh_pct), 2) AS average_current_soh,

    COUNT(*) FILTER (
        WHERE retired_date IS NOT NULL
    ) AS retired_batteries

FROM read_csv_auto('data/raw/batteries.csv')

GROUP BY manufacturing_lot, supplier

ORDER BY retired_batteries DESC, total_batteries DESC
"""

result = con.execute(query).fetchdf()

result.to_csv(
    "reports/lot_age_analysis.csv",
    index=False
)

print(result.to_string(index=False))

con.close()