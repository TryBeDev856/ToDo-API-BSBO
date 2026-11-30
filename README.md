
# ToDo API — матрица Эйзенхауэра

Учебное API на FastAPI, SQLAlchemy и PostgreSQL. FastAPI создаёт Swagger UI на /docs и ReDoc на /redoc.

## Запуск

В PowerShell из папки проекта:

    python -m venv venv
    .\venv\Scripts\python.exe -m pip install -r requirements.txt
    .\venv\Scripts\python.exe check_connection.py --seed
    .\venv\Scripts\python.exe -m uvicorn main:app --reload

Перед проверкой задайте DATABASE_URL в локальном .env. Для Supabase подойдёт строка Session pooler из окна Connect с sslmode=require. Пароль со специальными символами в URI требует процентного кодирования. .env исключён из Git. Ключ --seed заполняет только пустую таблицу.

## API

- GET / и GET /health показывают версию и состояние соединения.
- GET и POST /api/v2/tasks возвращают список и создают задачу.
- GET /api/v2/tasks/quadrant/Q1, GET /api/v2/tasks/status/pending и GET /api/v2/tasks/search?q=проект фильтруют задачи.
- GET, PUT и DELETE /api/v2/tasks/1 читают, обновляют и удаляют задачу. PATCH /api/v2/tasks/1/complete отмечает её выполненной.
- GET /api/v2/stats считает задачи по квадрантам и статусам.
- GET /api/v2/stats/deadlines возвращает сроки незавершённых задач.
- GET /api/v2/tasks/today возвращает задачи с дедлайном сегодня по Москве.
- GET /api/v2/stats/timing считает выполнение в срок, с опозданием и текущие просрочки.

APScheduler пересчитывает приоритет незавершённых задач при старте и ежедневно в 09:00 МСК. Запускайте учебный сервер в одном процессе, чтобы планировщик не дублировал запуски.

Для POST передайте название, булеву важность и при необходимости deadline_at. Формат дедлайна — дата ISO (до конца дня по Москве) или дата и время с часовым поясом. Остаток считают в календарных днях по Москве. Три дня и меньше означают срочную задачу. Список задач и статистика читают PostgreSQL.

Автор — Зюбин А. Д., БСБО-12-23.
