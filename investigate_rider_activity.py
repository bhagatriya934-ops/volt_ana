import duckdb

con = duckdb.connect()

query = """
SELECT
    COUNT(*) AS total_riders,

    COUNT(DISTINCT rider_id) AS unique_riders,

    MIN(signup_date) AS earliest_signup,

    MAX(signup_date) AS latest_signup,

    COUNT(*) FILTER (
        WHERE kyc_verified = TRUE
    ) AS verified_riders,

    COUNT(*) FILTER (
        WHERE kyc_verified = FALSE
    ) AS unverified_riders

FROM read_csv_auto('data/raw/riders.csv')
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

result.to_csv(
    'reports/rider_activity_overview.csv',
    index=False
)

con.close()
