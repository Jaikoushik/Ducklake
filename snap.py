import duckdb
import os
from dotenv import load_dotenv
load_dotenv()

# Same config as your existing DuckLake
PG_DBNAME = "duck"
PG_HOST = "localhost"
PG_PORT = 5432
PG_USER = "postgres"
PG_PASSWORD = "koushik"
DATA_PATH = "s3://hcp-c89e4c82-162c-4e90-b3ee-885913857491/duck"
AWS_REGION = "us-east-1"
READ_KEY = os.getenv("READ_KEY")
READ_SECRET = os.getenv("READ_KEY_SECRET")

con = duckdb.connect()

con.execute("INSTALL httpfs;")
con.execute("LOAD httpfs;")
con.execute(f"SET s3_region='{AWS_REGION}';")
con.execute(f"SET s3_access_key_id='{READ_KEY}';")
con.execute(f"SET s3_secret_access_key='{READ_SECRET}';")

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

# 1) List all snapshots for this DuckLake
snapshots_df = con.execute("SELECT * FROM snapshots();").df()
print(snapshots_df)


snapshot_version = 15

df_old = con.execute(f"""
    SELECT *
    FROM my_table AT (VERSION => {snapshot_version}) LIMIT 10;
""").df()

print(df_old)
