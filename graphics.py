import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3
import os

folder = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(folder, "olist.db")
conn = sqlite3.connect(db_path)

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

query = """
SELECT 
    s.seller_id,
    AVG(r.review_score) as avg_score,
    COUNT(*) as total_orders,
    COUNT(CASE WHEN r.review_score <= 2 THEN 1 END) as bad_reviews,
    100.0 * COUNT(CASE WHEN r.review_score <= 2 THEN 1 END) / COUNT(*) as bad_percent,
    100.0 * SUM(CASE 
        WHEN julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) > 0 THEN 1 
        ELSE 0 
    END) / COUNT(*) as delay_percent
FROM sellers s
JOIN items i ON s.seller_id = i.seller_id
JOIN orders o ON i.order_id = o.order_id
JOIN reviews r ON o.order_id = r.order_id
WHERE o.order_delivered_customer_date IS NOT NULL
GROUP BY s.seller_id
HAVING total_orders >= 5
"""

df = pd.read_sql_query(query, conn)

query2 = """
SELECT 
    CASE 
        WHEN julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) > 0 THEN 'С задержкой'
        ELSE 'Без задержки'
    END as delivery_status,
    AVG(r.review_score) as avg_score,
    COUNT(*) as total_orders
FROM orders o
JOIN reviews r ON o.order_id = r.order_id
WHERE o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status
"""
df_delay = pd.read_sql_query(query2, conn)

conn.close()

df['seller_short_id'] = df['seller_id'].str[:8] + '…'

df_sorted = df.nlargest(10, 'bad_reviews').copy()
df_sorted['seller_short_id'] = df_sorted['seller_id'].str[:8] + '…'

plt.figure(figsize=(12, 6))
colors = sns.color_palette('Reds_r', len(df_sorted))
bars = plt.barh(df_sorted['seller_short_id'], df_sorted['bad_reviews'], color=colors, edgecolor='black')
plt.title('10 продавцов c наибольшим числом плохих отзывов', fontsize=14)
plt.xlabel('Количество плохих отзывов')
plt.ylabel('ID продавца')
for bar, val in zip(bars, df_sorted['bad_reviews']):
    plt.text(val + 5, bar.get_y() + bar.get_height()/2, str(val), va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(folder, 'top_bad_sellers.png'), dpi=150, bbox_inches='tight')
plt.show()

plt.figure(figsize=(6, 5))
bars = plt.bar(df_delay['delivery_status'], df_delay['avg_score'], 
               color=['green', 'red'], edgecolor='black', width=0.7)
plt.title('Средняя оценка в зависимости от задержки доставки', fontsize=14)
plt.xlabel('Статус доставки')
plt.ylabel('Средняя оценка')
plt.ylim(0, 5)
for bar, val in zip(bars, df_delay['avg_score']):
    plt.text(bar.get_x() + bar.get_width()/2, val + 0.1, f'{val:.2f}', ha='center', fontsize=11)
plt.tight_layout()
plt.savefig(os.path.join(folder, 'delay_vs_score.png'), dpi=150, bbox_inches='tight')
plt.show()

df_delay_sorted = df.nlargest(10, 'delay_percent').copy()
df_delay_sorted['seller_short_id'] = df_delay_sorted['seller_id'].str[:8] + '…'

plt.figure(figsize=(12, 6))
colors = sns.color_palette('Blues_d', len(df_delay_sorted))
bars = plt.barh(df_delay_sorted['seller_short_id'], df_delay_sorted['delay_percent'], color=colors, edgecolor='black')
plt.title('10 продавцов c самой высокой долей задержек', fontsize=14)
plt.xlabel('Доля задержек (%)')
plt.ylabel('ID продавца')
for i, (bar, val) in enumerate(zip(bars, df_delay_sorted['delay_percent'])):
    plt.text(val + 1, bar.get_y() + bar.get_height()/2, f'{val:.1f}%', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(folder, 'top_delay_sellers.png'), dpi=150, bbox_inches='tight')
plt.show()

plt.figure(figsize=(10, 6))
sns.histplot(df['avg_score'], bins=20, kde=True, color='steelblue', edgecolor='black')
plt.title('Распределение средних оценок продавцов', fontsize=14)
plt.xlabel('Средняя оценка')
plt.ylabel('Количество продавцов')
plt.savefig(os.path.join(folder, 'hist_avg_score.png'), dpi=150, bbox_inches='tight')
plt.show()

top_percent = df.nlargest(10, 'bad_percent').copy()
top_percent['seller_short_id'] = top_percent['seller_id'].str[:8] + '…'

plt.figure(figsize=(12, 6))
colors = sns.color_palette('Oranges_r', len(top_percent))
bars = plt.barh(top_percent['seller_short_id'], top_percent['bad_percent'], color=colors, edgecolor='black')
plt.title('10 продавцов c самым высоким % плохих отзывов', fontsize=14)
plt.xlabel('Доля плохих отзывов (%)')
plt.ylabel('ID продавца')
for i, (bar, val) in enumerate(zip(bars, top_percent['bad_percent'])):
    plt.text(val + 1, bar.get_y() + bar.get_height()/2, f'{val:.1f}%', va='center', fontsize=9)
plt.tight_layout()
plt.savefig(os.path.join(folder, 'top_bad_percent.png'), dpi=150, bbox_inches='tight')
plt.show()

df['seller_group'] = pd.cut(df['total_orders'], 
                             bins=[0, 10, 50, 200, float('inf')], 
                             labels=['1-10', '11-50', '51-200', '200+'])
bad_by_group = df.groupby('seller_group', observed=True)['bad_reviews'].sum()

plt.figure(figsize=(8, 8))
plt.pie(bad_by_group, labels=bad_by_group.index, autopct='%1.1f%%', 
        colors=['#ff9999','#66b3ff','#99ff99','#ffcc99'], startangle=90)
plt.title('Распределение плохих отзывов по группам продавцов', fontsize=14)
plt.savefig(os.path.join(folder, 'bad_reviews_pie.png'), dpi=150, bbox_inches='tight')
plt.show()
