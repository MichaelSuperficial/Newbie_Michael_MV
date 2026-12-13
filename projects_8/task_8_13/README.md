# task_8_13 — «Анализ цен» (Flask + SQLAlchemy + pandas)

Одностраничное приложение, которое считает метрики и рисует графики по таблицам
`prices` и `products` базы `student_task`. Данные не дублируются в коде: всё
читается из PostgreSQL через SQLAlchemy и pandas.

## Запуск

```bash
pip install -r requirements.txt
python app.py
```

Приложение откроется на <http://127.0.0.1:5000>.

Строка подключения по умолчанию:

```
postgresql+psycopg2://postgres:student@localhost:5435/student_task
```

Её можно переопределить переменной окружения `DB_URL`.

## Что на странице

* 5 кнопок-метрик: средняя цена, медиана, стандартное отклонение,
  максимальная цена, количество товаров;
* 2 кнопки-графика: средняя цена по категориям и распределение цен (PNG);
* кнопка «Очистить», которая убирает результаты без перезагрузки страницы.

Все запросы идут через `fetch`, ответы вставляются через `innerHTML`.
Пока идёт запрос, показывается состояние «Загрузка…», при сбое — сообщение
об ошибке.

## Структура

```
task_8_13/
├── app.py              # Flask, SQLAlchemy, pandas, matplotlib
├── requirements.txt
├── templates/index.html
└── static/
    ├── style.css       # переменные, grid, hover, сброс стилей
    └── script.js       # fetch, состояния загрузки и ошибки
```

## API

| Маршрут | Ответ |
| --- | --- |
| `GET /api/value/avg-price` | JSON, средняя цена |
| `GET /api/value/median-price` | JSON, медиана |
| `GET /api/value/std-price` | JSON, стандартное отклонение |
| `GET /api/value/max-price` | JSON, максимальная цена |
| `GET /api/value/total-products` | JSON, число товаров |
| `GET /api/chart/category-bar` | PNG, средняя цена по категориям |
| `GET /api/chart/price-hist` | PNG, гистограмма распределения цен |
| `GET /api/test` | JSON, проверка доступности API |
