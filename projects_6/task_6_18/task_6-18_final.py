import psycopg2
import pandas as pd

conn = psycopg2.connect(
    host="localhost",
    port="5435",
    user="postgres",
    password="student",
    database="student_task"
)

q = "SELECT p.name, p.category, pr.price FROM prices pr JOIN products p ON pr.product_id = p.id;"
df = pd.read_sql_query(q, conn)

print("Среднее:", round(df['price'].mean(), 2), "руб.")
print("Медиана:", round(df['price'].median(), 2), "руб.")
print("Стд отклонение:", round(df['price'].std(), 2), "руб.")
print("Минимум:", round(df['price'].min(), 2), "руб.")
print("Максимум:", round(df['price'].max(), 2), "руб.")

q1 = df['price'].quantile(0.25)
q2 = df['price'].quantile(0.50)
q3 = df['price'].quantile(0.75)
iqr = q3 - q1

print("\nQ1:", q1, "Q2:", q2, "Q3:", q3)
print("IQR:", iqr)

print("\nТовары дороже Q3:")
print(df[df['price'] > q3][['name', 'category', 'price']])

stats = df.groupby('category')['price'].agg(['count', 'mean', 'median', 'std'])
print("\nСтатистика по категориям:")
print(stats.sort_values(by='mean', ascending=False))

spread = df.groupby('name')['price'].agg(['min', 'max'])
spread['diff'] = spread['max'] - spread['min']
print("\nТоп-5 разбросов цен:")
print(spread.sort_values(by='diff', ascending=False).head(5))

conn.close()