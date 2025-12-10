# append_and_query.py
import duckdb
import os 
from dotenv import load_dotenv
load_dotenv()

# ========= CONFIG (same as above) =========
PG_DBNAME = "duck"
PG_HOST = "localhost"
PG_PORT = 5432
PG_USER = "postgres"
PG_PASSWORD = "koushik"

DATA_PATH = "s3://hcp-c89e4c82-162c-4e90-b3ee-885913857491/duck"

AWS_REGION = "us-east-1"

WRITE_KEY = os.getenv("WRITE_KEY")
WRITE_SECRET = os.getenv("WRITE_KEY_SECRET")

READ_KEY = os.getenv("READ_KEY")
READ_SECRET = os.getenv("READ_KEY_SECRET")

# New CSV to append
NEW_PATH = r"C:/Users/koush/Desktop/sapai/split_15.csv"
# or e.g. NEW_PATH = "s3://.../new_batch.csv"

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

# 1) Append with WRITE creds
con.execute(f"SET s3_access_key_id='{WRITE_KEY}';")
con.execute(f"SET s3_secret_access_key='{WRITE_SECRET}';")

con.execute(f"""
    INSERT INTO my_table
    SELECT *
    FROM read_csv_auto('{NEW_PATH}');
""")

# 2) Query with READ creds (optional but matches your transparency goal)
con.execute(f"SET s3_access_key_id='{READ_KEY}';")
con.execute(f"SET s3_secret_access_key='{READ_SECRET}';")

df_all = con.execute("SELECT * FROM my_table;").df()
print(df_all)
