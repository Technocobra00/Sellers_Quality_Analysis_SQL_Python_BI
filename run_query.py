import sqlite3
import pandas as pd
import os

folder = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(folder, "olist.db")
conn = sqlite3.connect(db_path)

with open(os.path.join(folder, "queries.sql"), "r", encoding="utf-8") as f:
    content = f.read()

queries = [q.strip() for q in content.split(";") if q.strip()]

for i, query in enumerate(queries):
    print(f"\n--- Запрос {i+1} ---")
    df = pd.read_sql_query(query, conn)
    print(df)
    
    csv_path = os.path.join(folder, f"query_{i+1}.csv")
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")

conn.close()