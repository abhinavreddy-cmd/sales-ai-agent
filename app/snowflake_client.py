import os
import json
import urllib.parse
from sqlalchemy import create_engine, text
from app.config import settings


def connect():
    try:
        user = os.getenv("SNOWFLAKE_USER") or settings.SNOWFLAKE_USER
        password = urllib.parse.quote(os.getenv("SNOWFLAKE_PASSWORD") or settings.SNOWFLAKE_PASSWORD)
        warehouse = os.getenv("SNOWFLAKE_WAREHOUSE") or settings.SNOWFLAKE_WAREHOUSE
        account = os.getenv("SNOWFLAKE_ACCOUNT") or settings.SNOWFLAKE_ACCOUNT
        database = os.getenv("SNOWFLAKE_DATABASE") or settings.SNOWFLAKE_DATABASE
        schema = os.getenv("SNOWFLAKE_SCHEMA") or settings.SNOWFLAKE_SCHEMA
        role = os.getenv("SNOWFLAKE_ROLE") or settings.SNOWFLAKE_ROLE

        conn_str = (
            f"snowflake://{user}:{password}@{account}/{database}"
            f"?warehouse={warehouse}&role={role}&schema={schema}"
        )

        engine = create_engine(conn_str, pool_size=3, pool_recycle=1800, connect_args={"timeout": 3600})
        conn = engine.connect()
        return {"conn": conn, "engine": engine}
    except Exception as e:
        print("Error connecting to Snowflake:", e)
        return None


def terminate_conn(conn_obj):
    try:
        if conn_obj and "conn" in conn_obj and conn_obj["conn"]:
            conn_obj["conn"].close()
    except Exception:
        pass


def run_query(connection_obj, query, params=None):
    if connection_obj is None:
        connection_obj = connect()
        if connection_obj is None:
            raise RuntimeError("Unable to connect to Snowflake")

    conn = connection_obj["conn"]
    try:
        if params:
            result = conn.execute(text(query), params)
        else:
            result = conn.execute(text(query))
        rows = result.fetchall()
        cols = result.keys()
        data = [dict(zip(cols, r)) for r in rows]
        return data
    except Exception as ex:
        # try reconnect once
        try:
            connection_obj = connect()
            conn = connection_obj["conn"]
            result = conn.execute(text(query))
            rows = result.fetchall()
            cols = result.keys()
            data = [dict(zip(cols, r)) for r in rows]
            return data
        except Exception as ex2:
            raise ex2


# Project-specific functions
def fetch_boats_by_ids(ids):
    if not ids:
        return []
    conn_obj = connect()
    if not conn_obj:
        return []

    id_list = ",".join([f"'{str(i)}'" for i in ids])
    #print(id_list)

    query = f"""
        SELECT 
        BOATID,
        BOATNAME,
        BRAND,
        CATEGORY,
        TYPE,
        YEAR,
        PRICE_USD,
        SIZE_FT,
        ENGINETYPE,
        HORSEPOWER,
        FUELTYPE,
        FUELCAPACITY_GAL,
        PASSENGER_CAPACITY,
        KEY_SPECS,
        DESCRIPTION,
        LOCATION,
        AVAILABLE
    FROM SALES_AGENT.DATA.MARINEMAX_BOATS
        WHERE BOATID IN ({id_list})
    """
    print(query)
    rows = run_query(conn_obj, query)
    print(rows)
    terminate_conn(conn_obj)
    return rows

def log_email(email_id, customer_email, intent, boats_suggested, response_text):
    conn_obj = connect()
    if not conn_obj:
        return False

    conn = conn_obj["conn"]

    # Ensure boats_suggested is a REAL Python list (not a string)
    boats_json = boats_suggested if boats_suggested else []

    query = text("""
        INSERT INTO email_log (
            email_id,
            customer_email,
            intent,
            boats_suggested,
            response_text,
            timestamp
        )
        VALUES (
            :email_id,
            :customer_email,
            :intent,
            :boats_json,
            :response_text,
            CURRENT_TIMESTAMP()
        )
    """)

    params = {
        "email_id": email_id,
        "customer_email": customer_email,
        "intent": intent,
        "boats_json": boats_json,    # Python object → Snowflake VARIANT automatically
        "response_text": response_text
    }

    conn.execute(query, params)
    terminate_conn(conn_obj)
    return True
