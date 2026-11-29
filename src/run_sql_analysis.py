
import sqlite3
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "data" / "processed" / "tradesight.db"
SQL_FILE = BASE_DIR / "sql" / "analysis_queries.sql"

connection = sqlite3.connect(DB_FILE)

with open(SQL_FILE, "r", encoding="utf-8") as file:
    sql_content = file.read()

# Split individual queries
queries = [
    query.strip()
    for query in sql_content.split(";")
    if query.strip()
]

for index, query in enumerate(queries, start=1):
    print("\n" + "=" * 60)
    print(f"QUERY {index}")
    print("=" * 60)

    cursor = connection.execute(query)

    if cursor.description:
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        print(columns)
        for row in rows:
            print(row)

connection.close()

print("\nSQL analysis completed.")
