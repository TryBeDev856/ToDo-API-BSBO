# ToDo API — матрица Эйзенхауэра

Учебное API на Python, FastAPI и Uvicorn. Четыре задачи хранятся
в памяти. API возвращает задачи, фильтрует их и считает статистику.

## Запуск

Выполните из папки проекта в Git Bash на Windows.

    python -m venv venv
    source venv/Scripts/activate
    python -m pip install -r requirements.txt
    python -m uvicorn main:app --reload

Документация — http://127.0.0.1:8000/docs.

## Маршруты

| Метод и путь | Что возвращает |
| --- | --- |
| GET / | Приветствие и метаданные API |
| GET /tasks | Все задачи и их количество |
| GET /tasks/quadrant/Q1 | Задачи квадранта Q1 (доступны Q1–Q4) |
| GET /tasks/stats | Всего задач, по квадрантам и статусам |
| GET /tasks/status/completed | Выполненные задачи (pending — незавершённые) |
| GET /tasks/search?q=проект | Поиск по названию или описанию |
| GET /tasks/1 | Задача по числовому ID |

Поиск игнорирует регистр и пробелы по краям запроса. Для запроса
короче двух символов сервер возвращает 422, для поиска без совпадений — 404.

## Проверка

    python -m pip install -r requirements-dev.txt
    python -m unittest -v test_main

Автор — Зюбин А. Д., БСБО-12-23.
