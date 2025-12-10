# create_table.py
import duckdb

# ========= CONFIG =========
PG_DBNAME = "duck"
PG_HOST = "localhost"
PG_PORT = 5432
PG_USER = "postgres"
PG_PASSWORD = "koushik"

CSV_PATH = r"C:/Users/koush/Desktop/sapai/split_2.csv"
DATA_PATH = "s3://hcp-c89e4c82-162c-4e90-b3ee-885913857491/duck"

AWS_REGION = "us-east-1"

WRITE_KEY = "AKIAQNULY3IKEK2NUMPF"
WRITE_SECRET = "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"

READ_KEY = "AKIAQNULY3IKJ3MAVNET"
READ_SECRET = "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"

con = duckdb.connect()

# HTTPFS / S3
con.execute("INSTALL httpfs;")
con.execute("LOAD httpfs;")
con.execute(f"SET s3_region='{AWS_REGION}';")

# DuckLake + Postgres
con.execute("INSTALL ducklake;")
con.execute("INSTALL postgres;")
con.execute("LOAD ducklake;")
con.execute("LOAD postgres;")

con.execute(f"""
    ATTACH 'ducklake:postgres:dbname={PG_DBNAME} host={PG_HOST} port={PG_PORT} user={PG_USER} password={PG_PASSWORD}'
    AS my_ducklake
    (DATA_PATH '{DATA_PATH}/');
""")
con.execute("USE my_ducklake;")

# WRITE creds
con.execute(f"SET s3_access_key_id='{WRITE_KEY}';")
con.execute(f"SET s3_secret_access_key='{WRITE_SECRET}';")

# One-time table creation from first CSV

con.execute(f"""
    CREATE TABLE my_table AS
    SELECT *
    FROM read_csv_auto('{CSV_PATH}');
""")

# READ creds to check
con.execute(f"SET s3_access_key_id='{READ_KEY}';")
con.execute(f"SET s3_secret_access_key='{READ_SECRET}';")

df = con.execute("SELECT * FROM my_table LIMIT 10;").df()
print(df)
