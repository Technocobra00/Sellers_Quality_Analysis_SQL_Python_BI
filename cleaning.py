import pandas as pd
import os

folder = os.path.dirname(os.path.abspath(__file__))

files = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "sellers": "olist_sellers_dataset.csv"
}

for name, file in files.items():
    print(f"\n=== {name} ===")
    df = pd.read_csv(os.path.join(folder, file))
    
    print(f"Строк: {len(df)}")
    print(f"Столбцов: {len(df.columns)}")
    print(f"Пропуски:\n{df.isnull().sum()}")
    print(f"Дубликаты: {df.duplicated().sum()}")
    print(f"Типы данных:\n{df.dtypes}\n")

reviews = pd.read_csv(os.path.join(folder, "olist_order_reviews_dataset.csv"))
print(f"Оценки: {sorted(reviews['review_score'].unique())}")

items = pd.read_csv(os.path.join(folder, "olist_order_items_dataset.csv"))
print(f"Цены меньше 0: {(items['price'] < 0).sum()}")
print(f"Цены равны 0: {(items['price'] == 0).sum()}")
print(f"Максимальная цена: {items['price'].max()}\n")

orders = pd.read_csv(os.path.join(folder, "olist_orders_dataset.csv"))
print(f"Статусы заказов:")
print(orders['order_status'].value_counts())
