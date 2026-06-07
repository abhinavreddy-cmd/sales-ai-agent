from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
import os
from dotenv import load_dotenv

load_dotenv()

def test_conn():
    user = os.getenv("SNOWFLAKE_USER")
    password = quote_plus(os.getenv("SNOWFLAKE_PASSWORD"))
    account = os.getenv("SNOWFLAKE_ACCOUNT")
    warehouse = os.getenv("SNOWFLAKE_WAREHOUSE")
    database = os.getenv("SNOWFLAKE_DATABASE")
    schema = os.getenv("SNOWFLAKE_SCHEMA")

    conn_str = (
        f"snowflake://{user}:{password}@{account}/{database}/{schema}"
        f"?warehouse={warehouse}"
    )

    print("Connection string:")
    print(conn_str)

    try:
        engine = create_engine(conn_str)
        conn = engine.connect()
        result = conn.execute(text("SELECT CURRENT_VERSION()")).fetchone()

        print("Connected successfully! Snowflake version:", result[0])
        conn.close()

    except Exception as e:
        print("❌ Connection failed:", e)


if __name__ == "__main__":
    test_conn()
