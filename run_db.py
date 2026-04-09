import sqlite3
import pandas as pd
import os

folder = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(folder, "olist.db")
conn = sqlite3.connect(db_path)

orders = pd.read_csv(os.path.join(folder, "olist_orders_dataset.csv"))
items = pd.read_csv(os.path.join(folder, "olist_order_items_dataset.csv"))
reviews = pd.read_csv(os.path.join(folder, "olist_order_reviews_dataset.csv"))
sellers = pd.read_csv(os.path.join(folder, "olist_sellers_dataset.csv"))

orders.to_sql("orders", conn, if_exists="replace", index=False)
items.to_sql("items", conn, if_exists="replace", index=False)
reviews.to_sql("reviews", conn, if_exists="replace", index=False)
sellers.to_sql("sellers", conn, if_exists="replace", index=False)

print("orders:", len(orders))
print("items:", len(items))
print("reviews:", len(reviews))
print("sellers:", len(sellers))

conn.close()