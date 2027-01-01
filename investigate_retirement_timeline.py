import duckdb

con = duckdb.connect()

query = """
SELECT
    CASE
        WHEN retired_date IS NULL THEN 'Active'
        ELSE 'Retired'
    END AS battery_status,

    COUNT(*) AS battery_count,

    MIN(manufacture_date) AS earliest_manufacture,

    MAX(manufacture_date) AS latest_manufacture,

    MIN(commission_date) AS earliest_commission,

    MAX(commission_date) AS latest_commission,

    MIN(retired_date) AS earliest_retirement,

    MAX(retired_date) AS latest_retirement,

    ROUND(AVG(initial_soh_pct), 2) AS average_initial_soh,

    ROUND(AVG(current_soh_pct), 2) AS average_current_soh

FROM read_csv_auto('data/raw/batteries.csv')

GROUP BY battery_status
ORDER BY battery_status
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
