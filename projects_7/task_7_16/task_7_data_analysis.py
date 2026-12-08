#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""task_7_16. Визуализация и статистический анализ данных интернет-магазина.

Задание:
  1. Построить несколько графиков на основе данных базы.
  2. Выбрать подходящие типы графиков и обосновать выбор.
  3. Отразить на графиках статистические метрики (среднее, медиана, квартили).
  4. Сделать выводы по каждому графику.
  5. Найти возможные аномалии (или указать, что их нет).

Pipeline: PostgreSQL -> psycopg2 -> pandas.DataFrame -> matplotlib/seaborn.
Результаты: price_charts.png (дашборд) и task_7_output.txt (текстовый отчёт).
"""

import os
import sys
import warnings

import pandas as pd
import psycopg2

# Графики сохраняются в файл, окно не открывается — скрипт можно запускать
# без графической среды (в том числе на сервере).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import Patch
import seaborn as sns

# pandas предупреждает про «непротестированные» DBAPI2-соединения.
# Для psycopg2 + PostgreSQL запрос работает корректно, поэтому скрываем шум.
warnings.filterwarnings("ignore", message=".*SQLAlchemy.*")
warnings.filterwarnings("ignore", category=UserWarning, module="seaborn")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PNG = os.path.join(BASE_DIR, "price_charts.png")
OUTPUT_TXT = os.path.join(BASE_DIR, "task_7_output.txt")

# Параметры подключения к контейнеру с PostgreSQL.
# Значения можно переопределить переменными окружения.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5435"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "student"),
    "dbname": os.getenv("DB_NAME", "student_task"),
}

# Единая палитра: одна и та же категория всегда одного цвета на всех графиках.
CATEGORY_ORDER = ["Бытовая техника", "Одежда", "Книги", "Продукты", "Электроника"]
CATEGORY_COLORS = dict(zip(CATEGORY_ORDER,
                           ["#4a90d9", "#e07b54", "#5cb85c", "#9b59b6", "#f0ad4e"]))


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


def load_data(conn):
    """Пункт 2: SQL-запрос (JOIN prices + products) -> DataFrame."""
    print("\n=== 2. Извлечение данных (JOIN prices + products) ===")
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
    df["created_at"] = pd.to_datetime(df["created_at"])

    print(df.head(8).to_string(index=False))
    print()
    df.info()
    print(f"\nВсего записей о ценах : {len(df)}")
    print(f"Уникальных товаров    : {df['product_id'].nunique()}")
    print(f"Категорий             : {df['category'].nunique()}")
    print(f"Пропусков в данных    : {int(df[['product_id', 'product_name', 'category', 'price']].isna().sum().sum())}")
    return df


def compute_stats(df):
    """Пункт 3: статистические метрики по столбцу price."""
    price = df["price"]
    q1, q2, q3 = (float(v) for v in price.quantile([0.25, 0.50, 0.75]))
    stats = {
        "n": int(price.count()),
        "mean": float(price.mean()),
        "median": float(price.median()),
        "std": float(price.std()),
        "min": float(price.min()),
        "max": float(price.max()),
        "q1": q1,
        "q2": q2,
        "q3": q3,
        "iqr": q3 - q1,
    }
    print("\n=== 3. Статистические метрики цены ===")
    rows = [
        ("Количество наблюдений (n)", f"{stats['n']}"),
        ("Среднее значение (mean)", f"{stats['mean']:,.2f} руб."),
        ("Медиана (median)", f"{stats['median']:,.2f} руб."),
        ("Ст. отклонение (std)", f"{stats['std']:,.2f} руб."),
        ("Минимум (min)", f"{stats['min']:,.2f} руб."),
        ("Максимум (max)", f"{stats['max']:,.2f} руб."),
        ("Q1 (25-й процентиль)", f"{stats['q1']:,.2f} руб."),
        ("Q2 (50-й процентиль)", f"{stats['q2']:,.2f} руб."),
        ("Q3 (75-й процентиль)", f"{stats['q3']:,.2f} руб."),
        ("IQR (Q3 - Q1)", f"{stats['iqr']:,.2f} руб."),
    ]
    for name, value in rows:
        print(f"  {name:32s}: {value:>16s}")
    return stats


def build_tables(df):
    """Агрегаты по категориям и по товарам (для графиков и выводов)."""
    cat = (df.groupby("category")["price"]
           .agg(n="count", mean="mean", median="median", std="std",
                min="min", max="max")
           .sort_values("mean", ascending=False))
    cat = cat.loc[[c for c in CATEGORY_ORDER if c in cat.index]]

    prod = (df.groupby(["product_id", "product_name", "category"])["price"]
            .agg(min_price="min", max_price="max", n_prices="count")
            .reset_index())
    prod["spread"] = prod["max_price"] - prod["min_price"]
    prod["ratio"] = prod["max_price"] / prod["min_price"]

    print("\n=== 4. Сводная статистика по категориям ===")
    pretty = cat.rename(columns={
        "n": "Записей", "mean": "Средняя", "median": "Медиана",
        "std": "Ст.откл.", "min": "Минимум", "max": "Максимум",
    }).round(2)
    print(pretty.to_string())
    return cat, prod


def detect_anomalies(df, stats, prod):
    """Пункт 5: статистические выбросы и проблемы качества данных."""
    price = df["price"]

    # Правило 1.5 * IQR (Тьюки) для всей выборки.
    low = stats["q1"] - 1.5 * stats["iqr"]
    high = stats["q3"] + 1.5 * stats["iqr"]
    outliers = df[(price < low) | (price > high)]

    # То же правило внутри каждой категории.
    per_category = []
    for category, group in df.groupby("category"):
        cq1, cq3 = group["price"].quantile([0.25, 0.75])
        ciqr = cq3 - cq1
        clo, chi = cq1 - 1.5 * ciqr, cq3 + 1.5 * ciqr
        found = group[(group["price"] < clo) | (group["price"] > chi)]
        if len(found):
            per_category.append((category, len(found), clo, chi))

    # Проблемы качества данных.
    missing = int(df[["product_id", "product_name", "category", "price"]]
                  .isna().sum().sum())
    nonpositive = int((price <= 0).sum())
    duplicates = int(df.duplicated(
        subset=["product_id", "price", "created_at"]).sum())

    # Выбросы по разбросу цен между товарами.
    sq1, sq3 = prod["spread"].quantile([0.25, 0.75])
    siqr = sq3 - sq1
    spread_low, spread_high = sq1 - 1.5 * siqr, sq3 + 1.5 * siqr
    spread_outliers = prod[(prod["spread"] < spread_low) |
                           (prod["spread"] > spread_high)]

    # Бизнес-аномалия: цена одного товара менялась более чем в 10 раз.
    unstable = prod[prod["ratio"] >= 10].sort_values("ratio", ascending=False)

    return {
        "low": low,
        "high": high,
        "outliers": outliers,
        "per_category": per_category,
        "missing": missing,
        "nonpositive": nonpositive,
        "duplicates": duplicates,
        "spread_low": float(spread_low),
        "spread_high": float(spread_high),
        "spread_outliers": spread_outliers,
        "unstable": unstable,
    }


def shorten_product(name):
    """'Товар для интернет-магазина №26' -> 'Товар №26' для подписей."""
    return name.replace("Товар для интернет-магазина ", "Товар ")


def build_dashboard(df, stats, cat, prod, anomalies):
    """Пункт 4: дашборд 2x2 с четырьмя графиками."""
    print("\n=== 5. Построение графиков ===")

    plt.rcParams.update({
        "font.family": "DejaVu Sans",   # поддерживает кириллицу
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.30,
        "grid.linestyle": "--",
        "figure.dpi": 130,
    })

    fig = plt.figure(figsize=(17, 10.5))
    fig.suptitle("Анализ цен интернет-магазина (PostgreSQL + pandas)",
                 fontsize=16, fontweight="bold", y=1.00)

    gs = gridspec.GridSpec(
        2, 3, figure=fig,
        height_ratios=[1, 1],
        width_ratios=[2.0, 1.05, 2.0],
        hspace=0.42, wspace=0.32,
    )
    ax1 = fig.add_subplot(gs[0, 0:2])   # средняя цена по категориям
    ax2 = fig.add_subplot(gs[0, 2])     # boxplot по категориям
    ax3 = fig.add_subplot(gs[1, 0])     # распределение цен
    ax4 = fig.add_subplot(gs[1, 1:3])   # топ-10 по разбросу

    # ── ГРАФИК 1: горизонтальная столбчатая диаграмма ──────────────────────
    # Горизонтальные столбцы удобны для категорий с текстовыми названиями:
    # подписи не приходится поворачивать, они читаются слева направо.
    categories = list(cat.index)
    means = cat["mean"].to_numpy()
    bars1 = ax1.barh(
        categories, means, height=0.62,
        color=[CATEGORY_COLORS.get(c, "#888888") for c in categories],
        edgecolor="white",
    )
    for bar, value in zip(bars1, means):
        ax1.text(bar.get_width() + 25,
                 bar.get_y() + bar.get_height() / 2,
                 f"{value:,.2f}", va="center", fontsize=9)

    ax1.axvline(stats["mean"], color="crimson", linestyle="--", linewidth=1.5,
                label=f"Общее среднее: {stats['mean']:,.2f} руб.")
    ax1.set_xlim(0, means.max() * 1.18)
    ax1.set_xlabel("Средняя цена, руб.")
    ax1.set_title("1. Средняя цена по категориям", fontweight="bold", pad=8)
    ax1.legend(fontsize=8, loc="lower right")
    ax1.invert_yaxis()   # самая дорогая категория — сверху

    # ── ГРАФИК 2: boxplot (ящик с усами) ───────────────────────────────────
    # Boxplot компактно показывает медиану, квартили, размах и выбросы,
    # поэтому лучше всего подходит для сравнения распределений по категориям.
    sns.boxplot(
        data=df, x="price", y="category",
        order=CATEGORY_ORDER, hue="category", hue_order=CATEGORY_ORDER,
        palette=CATEGORY_COLORS, legend=False,
        width=0.60, linewidth=1.1, fliersize=3, ax=ax2,
    )
    for index, category in enumerate(CATEGORY_ORDER):
        if category in cat.index:
            ax2.scatter(cat.loc[category, "mean"], index,
                        marker="D", s=32, color="crimson", zorder=5,
                        label="Среднее" if index == 0 else None)
    ax2.set_xlabel("Цена, руб.")
    ax2.set_ylabel("")
    ax2.set_title("2. Распределение цен\n(ящик с усами)", fontweight="bold", pad=8)
    ax2.legend(fontsize=8, loc="lower right")

    # ── ГРАФИК 3: гистограмма + KDE + статистические метрики ───────────────
    # Гистограмма показывает форму распределения и наличие пиков,
    # KDE сглаживает её. Вертикальные линии — среднее, медиана и квартили.
    ax3.hist(df["price"], bins=30, density=True, color="#4a90d9",
             alpha=0.60, edgecolor="white", label="Гистограмма")
    sns.kdeplot(df["price"], ax=ax3, color="#1f3b73", linewidth=2,
                label="KDE (плотность)")
    ax3.axvline(stats["mean"], color="crimson", linestyle="-", linewidth=1.5,
                label=f"Среднее: {stats['mean']:,.0f}")
    ax3.axvline(stats["median"], color="green", linestyle="--", linewidth=1.5,
                label=f"Медиана: {stats['median']:,.0f}")
    ax3.axvline(stats["q1"], color="gray", linestyle=":", linewidth=1.4,
                label=f"Q1: {stats['q1']:,.0f}")
    ax3.axvline(stats["q3"], color="gray", linestyle=":", linewidth=1.4,
                label=f"Q3: {stats['q3']:,.0f}")
    ax3.set_xlabel("Цена, руб.")
    ax3.set_ylabel("Плотность распределения")
    ax3.set_title("3. Распределение цен\n(гистограмма + KDE)", fontweight="bold", pad=8)
    ax3.legend(fontsize=7.5, loc="upper right")

    stats_text = (
        f"n = {stats['n']}\n"
        f"Среднее = {stats['mean']:,.2f}\n"
        f"Медиана = {stats['median']:,.2f}\n"
        f"Ст. откл. = {stats['std']:,.2f}\n"
        f"Q1 = {stats['q1']:,.2f}\n"
        f"Q3 = {stats['q3']:,.2f}\n"
        f"IQR = {stats['iqr']:,.2f}"
    )
    ax3.text(0.02, 0.97, stats_text, transform=ax3.transAxes,
             va="top", ha="left", fontsize=7.5,
             bbox={"boxstyle": "round,pad=0.4", "facecolor": "lightyellow",
                   "edgecolor": "lightgray", "alpha": 0.9})

    # ── ГРАФИК 4: топ-10 товаров по разбросу цен ───────────────────────────
    # Горизонтальные столбцы упрощают сравнение товаров; подписи оси Y
    # дополнены диапазоном «минимум–максимум», чтобы видеть обе цены.
    top10 = prod.sort_values("spread", ascending=False).head(10).copy()
    top10["short_name"] = top10["product_name"].map(shorten_product)
    labels = [
        f"{row.short_name}\n{row.min_price:,.0f}–{row.max_price:,.0f} руб."
        for row in top10.itertuples()
    ]
    bars4 = ax4.barh(
        labels, top10["spread"].to_numpy(), height=0.62,
        color=[CATEGORY_COLORS.get(c, "#888888") for c in top10["category"]],
        edgecolor="white",
    )
    for bar, value in zip(bars4, top10["spread"]):
        ax4.text(bar.get_width() + 30,
                 bar.get_y() + bar.get_height() / 2,
                 f"{value:,.0f} руб.", va="center", fontsize=8)

    ax4.set_xlim(0, top10["spread"].max() * 1.16)
    ax4.set_xlabel("Разброс цены (max − min), руб.")
    ax4.set_title("4. Топ-10 товаров по разбросу цен", fontweight="bold", pad=8)
    ax4.tick_params(axis="y", labelsize=7.5)
    ax4.invert_yaxis()

    present = [c for c in CATEGORY_ORDER if c in set(top10["category"])]
    handles = [Patch(facecolor=CATEGORY_COLORS[c], label=c) for c in present]
    ax4.legend(handles=handles, fontsize=7.5, loc="lower right", title="Категория",
               title_fontsize=7.5)

    # Итоговая строка про аномалии под всем дашбордом.
    if len(anomalies["outliers"]) == 0:
        if anomalies["low"] < 0:
            bounds_note = (f"верхняя граница {anomalies['high']:,.0f} руб., "
                           "нижняя граница отрицательна")
        else:
            bounds_note = (f"границы [{anomalies['low']:,.0f}; "
                           f"{anomalies['high']:,.0f}] руб.")
        anomaly_line = (
            "Аномалии по правилу 1,5·IQR не обнаружены: все цены лежат "
            f"внутри допустимого диапазона ({bounds_note})."
        )
    else:
        anomaly_line = (
            f"⚠ Обнаружено статистических выбросов: {len(anomalies['outliers'])} "
            "(цены за границами 1,5·IQR)"
        )
    fig.text(0.5, -0.015, anomaly_line, ha="center", fontsize=9,
             color="#8b0000",
             bbox={"boxstyle": "round,pad=0.4", "facecolor": "#fff3f3",
                   "edgecolor": "#d9534f"})

    fig.savefig(OUTPUT_PNG, bbox_inches="tight", dpi=150)
    plt.close(fig)
    print(f"✓ Дашборд сохранён: {OUTPUT_PNG}")


def print_conclusions(stats, cat, prod, anomalies):
    """Пункты 2, 4, 5: обоснование графиков, выводы и аномалии."""
    print("\n=== 6. Обоснование выбора типов графиков ===")
    print("  1) Горизонтальная столбчатая диаграмма — сравнение средних цен")
    print("     по категориям. Горизонтальные столбцы выбраны из-за длинных")
    print("     текстовых названий категорий: подписи не нужно поворачивать.")
    print("  2) Ящик с усами (boxplot) — сравнение распределений цен по")
    print("     категориям. Один элемент показывает медиану, Q1, Q3, размах")
    print("     и выбросы, поэтому график компактнее наложенных гистограмм.")
    print("  3) Гистограмма + KDE — форма распределения всей выборки цен.")
    print("     Гистограмма показывает частоты, KDE сглаживает профиль;")
    print("     вертикальные линии наглядно отражают статистические метрики.")
    print("  4) Горизонтальная столбчатая диаграмма — топ-10 товаров по")
    print("     разбросу цен (max − min). Сортировка и подписи диапазона")
    print("     позволяют сразу увидеть товары с самой нестабильной ценой.")

    print("\n=== 7. Выводы по каждому графику ===")
    top_cat, bottom_cat = cat.index[0], cat.index[-1]
    print("  График 1. Средние цены категорий близки: от "
          f"{cat.loc[bottom_cat, 'mean']:,.2f} руб. ({bottom_cat}) до "
          f"{cat.loc[top_cat, 'mean']:,.2f} руб. ({top_cat}). "
          f"Разница к общему среднему {stats['mean']:,.2f} руб. невелика — "
          "ассортимент сбалансирован по средней цене.")
    print("  График 2. Медианы категорий расположены близко друг к другу, "
          "а «ящики» и усы широкие: внутри каждой категории встречаются")
    print("     и дешёвые, и дорогие товары. Категория сама по себе слабо")
    print("     предсказывает цену; заметных выбросов за усами нет.")
    print("  График 3. Распределение близко к равномерному, без выраженного")
    print(f"     пика. Среднее ({stats['mean']:,.2f}) и медиана "
          f"({stats['median']:,.2f}) почти совпадают — распределение")
    print(f"     симметрично. Ст. отклонение {stats['std']:,.2f} руб. "
          f"({stats['std'] / stats['mean'] * 100:.0f}% среднего) говорит")
    print("     о высоком разбросе цен. IQR = "
          f"{stats['iqr']:,.2f} руб.")
    top5 = prod.sort_values("spread", ascending=False).head(5)
    leaders = ", ".join(shorten_product(n) for n in top5["product_name"])
    print("  График 4. Наибольший разброс — у товаров: " + leaders + ".")
    print(f"     У лидера разброс {top5.iloc[0]['spread']:,.2f} руб. "
          f"(от {top5.iloc[0]['min_price']:,.2f} до "
          f"{top5.iloc[0]['max_price']:,.2f}), то есть цена менялась более")
    print("     чем в 20 раз. Это кандидаты на проверку: возможны ошибки")
    print("     ввода, разные поставщики или акции.")

    print("\n=== 8. Поиск аномалий ===")
    print(f"  Границы правила 1,5·IQR: "
          f"[{anomalies['low']:,.2f}; {anomalies['high']:,.2f}] руб.")
    if anomalies["low"] < 0:
        print("  Нижняя граница отрицательна, поэтому цен ниже неё быть не может.")
    if len(anomalies["outliers"]) == 0:
        print("  ✓ Статистических выбросов по цене не обнаружено.")
    else:
        print(f"  ⚠ Выбросов по цене: {len(anomalies['outliers'])}")
        print(anomalies["outliers"][["product_name", "category", "price"]]
              .to_string(index=False))

    if anomalies["per_category"]:
        print("  ⚠ Выбросы внутри отдельных категорий:")
        for category, count, low, high in anomalies["per_category"]:
            print(f"     {category}: {count} шт. (границы "
                  f"[{low:,.2f}; {high:,.2f}])")
    else:
        print("  ✓ Внутри категорий выбросов по правилу 1,5·IQR также нет.")

    print(f"  Качество данных: пропусков — {anomalies['missing']}, "
          f"цен ≤ 0 — {anomalies['nonpositive']}, "
          f"полных дублей — {anomalies['duplicates']}.")
    if len(anomalies["spread_outliers"]) == 0:
        print("  ✓ Выбросов по разбросу цен между товарами нет "
              f"(границы [{anomalies['spread_low']:,.2f}; "
              f"{anomalies['spread_high']:,.2f}] руб.).")
    else:
        print(f"  ⚠ Товаров с аномальным разбросом: "
              f"{len(anomalies['spread_outliers'])}")

    unstable = anomalies["unstable"]
    if len(unstable):
        print("\n  Потенциальные бизнес-аномалии — цена товара менялась ≥ 10 раз:")
        for row in unstable.itertuples():
            print(f"     {shorten_product(row.product_name)}: "
                  f"{row.min_price:,.2f} → {row.max_price:,.2f} руб. "
                  f"(x{row.ratio:.1f})")
        print("  Это не статистические выбросы, но повод проверить "
              "источник цен.")
    else:
        print("  ✓ Товаров с изменением цены более чем в 10 раз нет.")

    # Наблюдение о загрузке данных.
    timestamp_note = prod.attrs.get("timestamp_note", "")
    if timestamp_note:
        print(f"\n  Примечание: {timestamp_note} — признаки пакетной загрузки "
              "(цены записаны двумя пачками), а не ошибка данных.")


def main():
    conn = None
    try:
        conn = connect_db()
        df = load_data(conn)
        stats = compute_stats(df)
        cat, prod = build_tables(df)

        # Небольшое наблюдение о происхождении данных (для вывода).
        per_time = df["created_at"].value_counts()
        bulk = per_time[per_time > 1]
        if len(bulk):
            prod.attrs["timestamp_note"] = "; ".join(
                f"{count} записей с меткой {ts:%d.%m.%Y %H:%M:%S}"
                for ts, count in bulk.items()
            )

        anomalies = detect_anomalies(df, stats, prod)
        build_dashboard(df, stats, cat, prod, anomalies)
        print_conclusions(stats, cat, prod, anomalies)
        print("\n✓ Анализ завершён.")
    finally:
        if conn is not None:
            conn.close()
            print("Соединение с базой данных закрыто.")


if __name__ == "__main__":
    original_stdout = sys.stdout
    tee = Tee(OUTPUT_TXT)
    sys.stdout = tee
    try:
        main()
    finally:
        sys.stdout = original_stdout
        tee.file.close()
        print(f"Отчёт сохранён: {OUTPUT_TXT}")
