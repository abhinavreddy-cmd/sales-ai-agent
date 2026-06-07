import pandas as pd
import snowflake.connector
import os
from dotenv import load_dotenv

load_dotenv()

CSV_FILE = "marinemax_boats_1M.csv"

# 1. Connect to Snowflake
conn = snowflake.connector.connect(
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    user=os.getenv("SNOWFLAKE_USER"),
    password=os.getenv("SNOWFLAKE_PASSWORD"),
    role=os.getenv("SNOWFLAKE_ROLE"),
    warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
    database=os.getenv("SNOWFLAKE_DATABASE"),
    schema=os.getenv("SNOWFLAKE_SCHEMA"),
)

cursor = conn.cursor()

# 2. Load CSV
df = pd.read_csv(CSV_FILE)

print(f"Loaded {len(df)} rows from CSV")

# 3. Insert Data (fast + safe)
insert_sql = """
INSERT INTO MARINEMAX_BOATS (
    BoatID, BoatName, Brand, Category, Type, Year, Price_USD, Size_ft,
    EngineType, Horsepower, FuelType, FuelCapacity_gal,
    Passenger_Capacity, Key_Specs, Description, Location, Available
)
VALUES (
    %(BoatID)s, %(BoatName)s, %(Brand)s, %(Category)s, %(Type)s, %(Year)s,
    %(Price_USD)s, %(Size_ft)s, %(EngineType)s, %(Horsepower)s,
    %(FuelType)s, %(FuelCapacity_gal)s, %(Passenger_Capacity)s,
    %(Key_Specs)s, %(Description)s, %(Location)s, %(Available)s
)
"""

cursor.executemany(insert_sql, df.to_dict(orient="records"))

conn.commit()

print("✅ Data successfully loaded into Snowflake")

cursor.close()
conn.close()
