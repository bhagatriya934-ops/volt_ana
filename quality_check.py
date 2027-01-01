
# import duckdb
# from pathlib import Path

# DATA_FOLDER = Path("data/raw")

# con = duckdb.connect()

# for file in DATA_FOLDER.glob("*.csv"):

#     print("\n" + "=" * 60)
#     print("DATASET:", file.name)
#     print("=" * 60)

#     path = file.resolve().as_posix()

#     # Count records
#     row_count = con.execute(
#         f"SELECT COUNT(*) FROM read_csv_auto('{path}')"
#     ).fetchone()[0]

#     print("Total rows:", row_count)

#     # Check missing values
#     missing = con.execute(
#         f"""
#         SELECT *
#         FROM read_csv_auto('{path}')
#         LIMIT 0
#         """
#     ).description

#     columns = [col[0] for col in missing]

#     for column in columns:
#         count = con.execute(
#             f"""
#             SELECT COUNT(*)
#             FROM read_csv_auto('{path}')
#             WHERE "{column}" IS NULL
#             """
#         ).fetchone()[0]

#         if count > 0:
#             percentage = (count / row_count) * 100

#             print(
#                 f"Missing in {column}: {count} "
#                 f"({percentage:.2f}%)"
#             )

# con.close()


import duckdb
from pathlib import Path

file_path = Path("data/raw/station_hourly_status.csv").resolve().as_posix()

con = duckdb.connect()

query = f"""
SELECT
    telemetry_status,
    COUNT(*) AS total_records,
    COUNT(charged_3w_min) AS available_readings,
    COUNT(*) - COUNT(charged_3w_min) AS missing_readings
FROM read_csv_auto('{file_path}')
GROUP BY telemetry_status
ORDER BY missing_readings DESC
"""

result = con.execute(query).fetchdf()

print(result.to_string(index=False))

con.close()
