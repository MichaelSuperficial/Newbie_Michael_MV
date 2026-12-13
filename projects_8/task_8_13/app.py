#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""task_8_13. Flask-приложение «Анализ цен» над базой student_task.

Backend:
  * SQLAlchemy create_engine + pandas.read_sql;
  * эндпоинты метрик (/api/value/...) возвращают JSON;
  * эндпоинты графиков (/api/chart/...) возвращают PNG;
  * нейтральные имена маршрутов (без count/track/analytics/stats/pixel/ads).
Frontend:
  * семантическая разметка, отдельные style.css и script.js;
  * fetch + innerHTML, состояния «Загрузка…» и «Ошибка».
"""

from __future__ import annotations

import io
import os
from functools import wraps

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from flask import Flask, jsonify, render_template, send_file
from sqlalchemy import create_engine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Подключение к той же базе, с которой выполнялись задания 5–7.
DB_URL = os.getenv(
    "DB_URL",
    "postgresql+psycopg2://postgres:student@localhost:5435/student_task",
)
ENGINE = create_engine(DB_URL, pool_pre_ping=True, future=True)

app = Flask(__name__)

# Единая палитра категорий.
PALETTE = {
    "Бытовая техника": "#4a90d9",
    "Одежда": "#e07b54",
    "Книги": "#5cb85c",
    "Продукты": "#9b59b6",
    "Электроника": "#f0ad4e",
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": "--",
})


def fmt(value: float) -> str:
    """12345.6 -> '12 345,60' (русская запись)."""
    return f"{value:,.2f}".replace(",", " ").replace(".", ",")


def api_errors(view):
    """Оборачивает эндпоинт: любую ошибку возвращаем как JSON."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        try:
            return view(*args, **kwargs)
        except Exception as error:  # noqa: BLE001 - показываем текст на странице
            app.logger.exception("Ошибка API %s", view.__name__)
            return jsonify({"error": str(error)}), 500
    return wrapper


def load_prices() -> pd.DataFrame:
    """JOIN prices + products через SQLAlchemy engine."""
    query = """
        SELECT
            pr.price::float8 AS price,
            p.name           AS product_name,
            p.category       AS category
        FROM prices pr
        JOIN products p ON p.id = pr.product_id
    """
    return pd.read_sql(query, ENGINE)


def price_stats() -> dict:
    """Единый источник метрик для кнопок и графиков."""
    price = load_prices()["price"]
    return {
        "n": int(price.count()),
        "mean": float(price.mean()),
        "median": float(price.median()),
        "std": float(price.std()),
        "min": float(price.min()),
        "max": float(price.max()),
    }


def png_response(fig) -> object:
    """Сохраняет фигуру в PNG в памяти и отдаёт браузеру."""
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight", dpi=140)
    plt.close(fig)
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png")


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/test")
@api_errors
def api_test():
    return jsonify({"ok": True})


# ── Метрики (числа) ────────────────────────────────────────────────────────

@app.get("/api/value/avg-price")
@api_errors
def avg_price():
    stats = price_stats()
    return jsonify({
        "title": "Средняя цена",
        "value": round(stats["mean"], 2),
        "unit": "руб.",
        "format": "money",
        "hint": f"Среднее арифметическое по {stats['n']} записям о ценах.",
    })


@app.get("/api/value/median-price")
@api_errors
def median_price():
    stats = price_stats()
    return jsonify({
        "title": "Медиана цены",
        "value": round(stats["median"], 2),
        "unit": "руб.",
        "format": "money",
        "hint": "Половина цен ниже этого значения, половина — выше.",
    })


@app.get("/api/value/std-price")
@api_errors
def std_price():
    stats = price_stats()
    return jsonify({
        "title": "Стандартное отклонение",
        "value": round(stats["std"], 2),
        "unit": "руб.",
        "format": "money",
        "hint": "Насколько сильно цены отклоняются от среднего.",
    })


@app.get("/api/value/max-price")
@api_errors
def max_price():
    stats = price_stats()
    return jsonify({
        "title": "Максимальная цена",
        "value": round(stats["max"], 2),
        "unit": "руб.",
        "format": "money",
        "hint": "Самая высокая цена среди всех записей.",
    })


@app.get("/api/value/total-products")
@api_errors
def total_products():
    df = load_prices()
    return jsonify({
        "title": "Товаров в базе",
        "value": int(df["product_name"].nunique()),
        "unit": "шт.",
        "format": "int",
        "hint": "Уникальные товары, для которых есть записи о ценах.",
    })


# ── Графики (PNG) ──────────────────────────────────────────────────────────

@app.get("/api/chart/category-bar")
@api_errors
def chart_category_bar():
    """Столбчатая диаграмма: средняя цена по категориям + общее среднее."""
    df = load_prices()
    stats = price_stats()
    grouped = (df.groupby("category")["price"]
               .mean()
               .sort_values(ascending=False))

    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    bars = ax.barh(
        grouped.index, grouped.to_numpy(), height=0.62,
        color=[PALETTE.get(c, "#888888") for c in grouped.index],
        edgecolor="white",
    )
    for bar, value in zip(bars, grouped.to_numpy()):
        ax.text(bar.get_width() + 30,
                bar.get_y() + bar.get_height() / 2,
                fmt(value), va="center", fontsize=9)

    ax.axvline(stats["mean"], color="crimson", linestyle="--", linewidth=1.6,
               label=f"Среднее по всем ценам: {fmt(stats['mean'])} руб.")
    ax.set_xlim(0, grouped.max() * 1.18)
    ax.set_xlabel("Средняя цена, руб.")
    ax.set_title("Средняя цена по категориям", fontweight="bold", pad=10)
    ax.legend(fontsize=8, loc="lower right")
    ax.invert_yaxis()
    return png_response(fig)


@app.get("/api/chart/price-hist")
@api_errors
def chart_price_hist():
    """Гистограмма распределения цен + среднее и медиана."""
    df = load_prices()
    stats = price_stats()

    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    ax.hist(df["price"], bins=30, color="#4a90d9", alpha=0.65,
            edgecolor="white", label="Цены")
    ax.axvline(stats["mean"], color="crimson", linewidth=1.6,
               label=f"Среднее: {fmt(stats['mean'])} руб.")
    ax.axvline(stats["median"], color="green", linestyle="--", linewidth=1.6,
               label=f"Медиана: {fmt(stats['median'])} руб.")

    note = (
        f"n = {stats['n']}\n"
        f"Среднее = {fmt(stats['mean'])}\n"
        f"Медиана = {fmt(stats['median'])}\n"
        f"Ст. откл. = {fmt(stats['std'])}"
    )
    ax.text(0.02, 0.97, note, transform=ax.transAxes, va="top", ha="left",
            fontsize=8,
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "lightyellow",
                  "edgecolor": "lightgray", "alpha": 0.9})

    ax.set_xlabel("Цена, руб.")
    ax.set_ylabel("Количество записей")
    ax.set_title("Распределение цен", fontweight="bold", pad=10)
    ax.legend(fontsize=8, loc="upper right")
    return png_response(fig)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
