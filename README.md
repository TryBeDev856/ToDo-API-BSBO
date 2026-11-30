# ToDo API — матрица Эйзенхауэра

Учебное API на Python, FastAPI и Uvicorn. Четыре задачи хранятся
в памяти. API создаёт и возвращает задачи, фильтрует их и считает статистику.
Данные, добавленные при работе сервера, сбрасываются после перезапуска.

## Запуск

Выполните из папки проекта в Git Bash на Windows.

    python -m venv venv
    source venv/Scripts/activate
    python -m pip install -r requirements.txt
    python -m uvicorn main:app --reload

Swagger UI — http://127.0.0.1:8000/docs. ReDoc — http://127.0.0.1:8000/redoc.

## Маршруты

| Метод и путь | Что возвращает |
| --- | --- |
| GET / | Приветствие и метаданные API |
| GET /api/v1/tasks | Все задачи и их количество |
| POST /api/v1/tasks | Новая задача с присвоенным ID и квадрантом |
| GET /api/v1/tasks/quadrant/Q1 | Задачи квадранта Q1 (доступны Q1–Q4) |
| GET /api/v1/stats | Всего задач, по квадрантам и статусам |
| GET /api/v1/tasks/status/completed | Выполненные задачи (pending — незавершённые) |
| GET /api/v1/tasks/search?q=проект | Поиск по названию или описанию |
| GET /api/v1/tasks/1 | Задача по числовому ID |
| PUT /api/v1/tasks/1 | Обновление переданных полей |
| PATCH /api/v1/tasks/1/complete | Отметка о выполнении |
| DELETE /api/v1/tasks/1 | Удаление, HTTP 204 |

Поиск игнорирует регистр и пробелы по краям запроса. Для запроса
короче двух символов сервер возвращает 422, для поиска без совпадений — 404.

## Создание задачи

В Swagger UI отправьте в POST /api/v1/tasks, например:

    {"title": "Подготовить отчёт", "is_important": true, "is_urgent": false}

Сервер создаст задачу в Q2 и вернёт 201. Поле description необязательно.
Название должно содержать от 3 до 100 символов после удаления крайних
пробелов. Признаки важности и срочности принимают булевы значения и строки true/false.
Неверный тип, отсутствующее обязательное или лишнее поле дают 422.

## Проверка

    python -m pip install -r requirements-dev.txt
    python -m unittest -v

Автор — Зюбин А. Д., БСБО-12-23.
