# Главный файл приложения
from fastapi import FastAPI, HTTPException, Query
from typing import Any, Annotated
from datetime import datetime

app = FastAPI(
    title="ToDo лист API",
    description="API для управления задачами с использованием матрицы Эйзенхауэра",
    version="1.0.0",
    contact={"name": "Зюбин А. Д."},
)

# Временное хранилище (позже будет заменено на PostgreSQL)
tasks_db: list[dict[str, Any]] = [
    {
        "id": 1,
        "title": "Сдать проект по FastAPI",
        "description": "Завершить разработку API и написать документацию",
        "is_important": True,
        "is_urgent": True,
        "quadrant": "Q1",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 2,
        "title": "Изучить SQLAlchemy",
        "description": "Прочитать документацию и попробовать примеры",
        "is_important": True,
        "is_urgent": False,
        "quadrant": "Q2",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 3,
        "title": "Сходить на лекцию",
        "description": None,
        "is_important": False,
        "is_urgent": True,
        "quadrant": "Q3",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 4,
        "title": "Посмотреть сериал",
        "description": "Новый сезон любимого сериала",
        "is_important": False,
        "is_urgent": False,
        "quadrant": "Q4",
        "completed": True,
        "created_at": datetime.now()
    },
]

QUADRANTS = ("Q1", "Q2", "Q3", "Q4")


@app.get("/")
async def get_info() -> dict[str, Any]:
    return {
        "message": "Привет, студент!",
        "api_title": app.title,
        "api_description": app.description,
        "api_version": app.version,
        "api_author": app.contact["name"],
    }


@app.get("/tasks")
async def get_all_tasks() -> dict[str, Any]:
    return {"count": len(tasks_db), "tasks": tasks_db}


@app.get("/tasks/quadrant/{quadrant}")
async def get_tasks_by_quadrant(quadrant: str) -> dict[str, Any]:
    if quadrant not in QUADRANTS:
        raise HTTPException(400, "Неверный квадрант. Используйте Q1, Q2, Q3 или Q4.")
    tasks = [task for task in tasks_db if task["quadrant"] == quadrant]
    return {"quadrant": quadrant, "count": len(tasks), "tasks": tasks}


@app.get("/tasks/stats")
async def get_tasks_stats() -> dict[str, Any]:
    by_quadrant = dict.fromkeys(QUADRANTS, 0)
    by_status = {"completed": 0, "pending": 0}
    for task in tasks_db:
        by_quadrant[task["quadrant"]] += 1
        status = "completed" if task["completed"] else "pending"
        by_status[status] += 1
    return {
        "total_tasks": len(tasks_db),
        "by_quadrant": by_quadrant,
        "by_status": by_status,
    }


@app.get("/tasks/status/{status}")
async def get_tasks_by_status(status: str) -> dict[str, Any]:
    if status not in ("completed", "pending"):
        raise HTTPException(404, "Статус не найден. Используйте completed или pending.")
    completed = status == "completed"
    tasks = [task for task in tasks_db if task["completed"] == completed]
    return {"status": status, "count": len(tasks), "tasks": tasks}


@app.get("/tasks/search")
async def search_tasks(q: Annotated[str, Query(min_length=2)]) -> dict[str, Any]:
    query = q.strip()
    if len(query) < 2:
        raise HTTPException(422, "Введите минимум два символа без учёта пробелов по краям.")
    keyword = query.casefold()
    tasks = [
        task for task in tasks_db
        if keyword in task["title"].casefold()
        or keyword in (task["description"] or "").casefold()
    ]
    if not tasks:
        raise HTTPException(404, "Задачи по запросу не найдены.")
    return {"query": query, "count": len(tasks), "tasks": tasks}


# Общий маршрут с ID объявлен после /tasks/stats и /tasks/search.
@app.get("/tasks/{task_id}")
async def get_task_by_id(task_id: int) -> dict[str, Any]:
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    raise HTTPException(404, "Задача с таким ID не найдена.")
