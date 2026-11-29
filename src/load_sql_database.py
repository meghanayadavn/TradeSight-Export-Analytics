
import pandas as pd
import sqlite3
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "raw" / "da_b2b_orders.csv"
DB_DIR = BASE_DIR / "data" / "processed"
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_FILE = DB_DIR / "tradesight.db"

# Load CSV
df = pd.read_csv(DATA_FILE)

# Connect to SQLite
connection = sqlite3.connect(DB_FILE)

# Load data into SQL table
df.to_sql(
    "b2b_orders",
    connection,
    if_exists="replace",
    index=False
)

# Verify table
result = pd.read_sql_query(
    "SELECT COUNT(*) AS total_records FROM b2b_orders",
    connection
)

print("Database created successfully.")
print("Total records loaded:", result.iloc[0, 0])
print("Database location:", DB_FILE)

connection.close()
