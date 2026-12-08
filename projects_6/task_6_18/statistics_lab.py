#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""task_6_18. Статистический анализ цен: PostgreSQL + pandas.

Задание:
  1. Подключиться к PostgreSQL и проверить соединение.
  2. Выполнить JOIN prices + products и загрузить результат в DataFrame.
  3. Посчитать mean, median, std, min, max по price (с единицами измерения).
  4. Посчитать Q1, Q2, Q3, IQR и вывести товары с ценой выше Q3.
  5. Сгруппировать по category: count, mean, median, std (по убыванию средней).
  6. Для каждого товара найти min/max цену и разброс; топ-5 по разбросу.
"""

import os
import sys
import warnings

import pandas as pd
import psycopg2

# pandas предупреждает про «непротестированные» DBAPI2-соединения.
# Для psycopg2 + PostgreSQL запрос работает корректно, поэтому скрываем шум.
warnings.filterwarnings("ignore", message=".*SQLAlchemy.*")

# Параметры подключения к контейнеру с PostgreSQL.
# Значения можно переопределить переменными окружения.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5435"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "student"),
    "dbname": os.getenv("DB_NAME", "student_task"),
}

OUTPUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "statistics_lab_output.txt")


class Tee:
    """Пишет вывод одновременно в консоль и в UTF-8 файл."""

    def __init__(self, path):
        self.terminal = sys.stdout
        self.file = open(path, "w", encoding="utf-8")

    def write(self, text):
        self.terminal.write(text)
        self.file.write(text)

    def flush(self):
        self.terminal.flush()
        self.file.flush()


def connect_db():
    """Пункт 1: подключение к PostgreSQL и проверка соединения."""
    print("=== 1. Подключение к PostgreSQL ===")
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            version = cur.fetchone()[0]
            cur.execute("SELECT current_database(), current_user;")
            db_name, db_user = cur.fetchone()
        print("✓ Подключение установлено")
        print(f"  База данных: {db_name}, пользователь: {db_user}")
        print(f"  Сервер: {version.split(',')[0]}")
        return conn
    except Exception as error:
        print(f"✗ Ошибка при подключении: {error}")
        sys.exit(1)


def load_prices(conn):
    """Пункт 2: JOIN prices + products -> DataFrame."""
    print("\n=== 2. Выгрузка данных (JOIN prices + products) ===")
    query = """
        SELECT
            pr.id          AS price_id,
            p.id           AS product_id,
            p.name         AS product_name,
            p.category     AS category,
            pr.price       AS price,
            pr.created_at  AS created_at
        FROM prices pr
        JOIN products p ON pr.product_id = p.id
        ORDER BY p.id, pr.created_at
    """
    df = pd.read_sql_query(query, conn)
    df["price"] = pd.to_numeric(df["price"]).astype(float)

    print(df.head(10).to_string(index=False))
    print()
    df.info()
    print(f"Всего записей о ценах: {len(df)}")
    print(f"Уникальных товаров:    {df['product_id'].nunique()}")
    print(f"Категорий:             {df['category'].nunique()}")
    return df


def describe_prices(df):
    """Пункт 3: описательная статистика по price."""
    print("\n=== 3. Описательная статистика цены ===")
    price = df["price"]
    metrics = {
        "Среднее значение (mean)": price.mean(),
        "Медиана (median)": price.median(),
        "Ст. отклонение (std)": price.std(),
        "Минимальная цена (min)": price.min(),
        "Максимальная цена (max)": price.max(),
    }
    for name, value in metrics.items():
        print(f"  {name:32s}: {value:12.2f} руб.")

    mean_value = metrics["Среднее значение (mean)"]
    median_value = metrics["Медиана (median)"]
    print("\n  Вывод:")
    if abs(mean_value - median_value) < 1e-9:
        print("  Среднее совпадает с медианой — распределение симметрично.")
    elif mean_value > median_value:
        print("  Среднее больше медианы — есть дорогие товары, смещающие среднее вверх.")
    else:
        print("  Среднее меньше медианы — есть дешёвые товары, смещающие среднее вниз.")
    std_value = metrics["Ст. отклонение (std)"]
    print(f"  Стандартное отклонение {std_value:.2f} руб. показывает заметный разброс цен."
          if std_value > 0 else "  Разброса цен нет.")


def quartile_analysis(df):
    """Пункт 4: квартили, IQR и товары дороже Q3."""
    print("\n=== 4. Квартили и межквартильный размах (IQR) ===")
    price = df["price"]
    q1 = price.quantile(0.25)
    q2 = price.quantile(0.50)
    q3 = price.quantile(0.75)
    iqr = q3 - q1
    print(f"  Q1 (25%):      {q1:12.2f} руб.")
    print(f"  Q2 (50%):      {q2:12.2f} руб.")
    print(f"  Q3 (75%):      {q3:12.2f} руб.")
    print(f"  IQR (Q3 - Q1): {iqr:12.2f} руб.")

    in_range = price.between(q1, q3).mean() * 100
    print(f"\n  Доля цен в диапазоне [Q1, Q3]: {in_range:.1f}%")

    expensive = df[df["price"] > q3].sort_values("price", ascending=False)
    print(f"\n  Товары с ценой выше Q3 ({len(expensive)} записей):")
    print(expensive[["product_name", "category", "price"]]
          .rename(columns={"product_name": "Товар",
                           "category": "Категория",
                           "price": "Цена, руб."})
          .to_string(index=False))


def category_stats(df):
    """Пункт 5: статистика по категориям."""
    print("\n=== 5. Статистика по категориям ===")
    stats = (df.groupby("category")["price"]
             .agg(Записей="count",
                  Средняя="mean",
                  Медиана="median",
                  СтОтклонение="std")
             .round(2)
             .sort_values("Средняя", ascending=False))
    print(stats.to_string())
    print(f"\n  Самая дорогая категория (по средней цене): {stats.index[0]} "
          f"({stats.iloc[0]['Средняя']:.2f} руб.)")
    print(f"  Самая дешёвая категория (по средней цене):  {stats.index[-1]} "
          f"({stats.iloc[-1]['Средняя']:.2f} руб.)")


def top_spread(df):
    """Пункт 6: разброс цен по каждому товару, топ-5."""
    print("\n=== 6. Товары с наибольшим разбросом цен ===")
    grouped = (df.groupby(["product_id", "product_name", "category"])["price"]
               .agg(МинЦена="min", МаксЦена="max"))
    grouped["Разброс"] = grouped["МаксЦена"] - grouped["МинЦена"]
    top5 = (grouped.sort_values(["Разброс", "product_name"], ascending=[False, True])
            .head(5)
            .reset_index()
            .rename(columns={"product_name": "Товар", "category": "Категория"}))
    print(top5[["Товар", "Категория", "МинЦена", "МаксЦена", "Разброс"]]
          .round(2)
          .to_string(index=False))


def main():
    conn = None
    try:
        conn = connect_db()
        df = load_prices(conn)
        describe_prices(df)
        quartile_analysis(df)
        category_stats(df)
        top_spread(df)
        print("\n✓ Анализ завершён.")
    finally:
        if conn is not None:
            conn.close()
            print("Соединение с базой данных закрыто.")


if __name__ == "__main__":
    original_stdout = sys.stdout
    tee = Tee(OUTPUT_FILE)
    sys.stdout = tee
    try:
        main()
    finally:
        sys.stdout = original_stdout
        tee.file.close()
        print(f"Отчёт сохранён: {OUTPUT_FILE}")
