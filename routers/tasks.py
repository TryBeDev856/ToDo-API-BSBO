from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Query, status

from schemas import TaskCreate


router = APIRouter(prefix="/tasks", tags=["tasks"])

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

QUADRANTS_BY_PRIORITY = {
    (True, True): "Q1",
    (True, False): "Q2",
    (False, True): "Q3",
    (False, False): "Q4",
}
QUADRANTS = tuple(QUADRANTS_BY_PRIORITY.values())


@router.get("")
async def get_all_tasks() -> dict[str, Any]:
    return {"count": len(tasks_db), "tasks": tasks_db}


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate) -> dict[str, Any]:
    global tasks_db
    entry = {
        "id": max((item["id"] for item in tasks_db), default=0) + 1,
        **task.model_dump(),
        "quadrant": QUADRANTS_BY_PRIORITY[task.is_important, task.is_urgent],
        "completed": False,
        "created_at": datetime.now(),
    }
    tasks_db = [*tasks_db, entry]
    return {"message": "Запись успешно создана!", "task": entry}


@router.get("/quadrant/{quadrant}")
async def get_tasks_by_quadrant(quadrant: str) -> dict[str, Any]:
    if quadrant not in QUADRANTS:
        raise HTTPException(400, "Неверный квадрант. Используйте Q1, Q2, Q3 или Q4.")
    tasks = [task for task in tasks_db if task["quadrant"] == quadrant]
    return {"quadrant": quadrant, "count": len(tasks), "tasks": tasks}


@router.get("/status/{status}")
async def get_tasks_by_status(status: str) -> dict[str, Any]:
    if status not in ("completed", "pending"):
        raise HTTPException(404, "Статус не найден. Используйте completed или pending.")
    completed = status == "completed"
    tasks = [task for task in tasks_db if task["completed"] == completed]
    return {"status": status, "count": len(tasks), "tasks": tasks}


@router.get("/search")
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
@router.get("/{task_id}")
async def get_task_by_id(task_id: int) -> dict[str, Any]:
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    raise HTTPException(404, "Задача с таким ID не найдена.")
