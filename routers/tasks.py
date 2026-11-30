from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Query, status

import database as db
from schemas import TaskCreate, TaskResponse, TaskUpdate


router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.get("")
async def get_all_tasks() -> dict[str, Any]:
    return {"count": len(db.tasks_db), "tasks": db.tasks_db}


@router.post("", status_code=status.HTTP_201_CREATED, response_model=TaskResponse)
async def create_task(task: TaskCreate) -> dict[str, Any]:
    entry = {
        "id": max((item["id"] for item in db.tasks_db), default=0) + 1,
        **task.model_dump(),
        "quadrant": db.QUADRANTS_BY_PRIORITY[task.is_important, task.is_urgent],
        "completed": False,
        "created_at": datetime.now(),
    }
    db.tasks_db = [*db.tasks_db, entry]
    return entry


@router.get("/quadrant/{quadrant}")
async def get_tasks_by_quadrant(quadrant: str) -> dict[str, Any]:
    if quadrant not in db.QUADRANTS:
        raise HTTPException(400, "Неверный квадрант. Используйте Q1, Q2, Q3 или Q4.")
    tasks = [task for task in db.tasks_db if task["quadrant"] == quadrant]
    return {"quadrant": quadrant, "count": len(tasks), "tasks": tasks}


@router.get("/status/{status}")
async def get_tasks_by_status(status: str) -> dict[str, Any]:
    if status not in ("completed", "pending"):
        raise HTTPException(404, "Статус не найден. Используйте completed или pending.")
    completed = status == "completed"
    tasks = [task for task in db.tasks_db if task["completed"] == completed]
    return {"status": status, "count": len(tasks), "tasks": tasks}


@router.get("/search")
async def search_tasks(q: Annotated[str, Query(min_length=2)]) -> dict[str, Any]:
    query = q.strip()
    if len(query) < 2:
        raise HTTPException(422, "Введите минимум два символа без учёта пробелов по краям.")
    keyword = query.casefold()
    tasks = [
        task for task in db.tasks_db
        if keyword in task["title"].casefold()
        or keyword in (task["description"] or "").casefold()
    ]
    if not tasks:
        raise HTTPException(404, "Задачи по запросу не найдены.")
    return {"query": query, "count": len(tasks), "tasks": tasks}


# Общий маршрут с ID объявлен после /tasks/stats и /tasks/search.
@router.get("/{task_id}", response_model=TaskResponse)
async def get_task_by_id(task_id: int) -> dict[str, Any]:
    return find_task(task_id)


def find_task(task_id: int) -> dict[str, Any]:
    task = next((item for item in db.tasks_db if item["id"] == task_id), None)
    if task is None:
        raise HTTPException(404, "Задача с таким ID не найдена.")
    return task


def save_task(task: dict[str, Any]) -> dict[str, Any]:
    db.tasks_db = [task if item["id"] == task["id"] else item for item in db.tasks_db]
    return task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, changes: TaskUpdate) -> dict[str, Any]:
    current = find_task(task_id)
    updated = current | changes.model_dump(exclude_unset=True)
    updated["quadrant"] = db.QUADRANTS_BY_PRIORITY[updated["is_important"], updated["is_urgent"]]
    if updated["completed"] != current["completed"]:
        updated["completed_at"] = datetime.now() if updated["completed"] else None
    return save_task(updated)


@router.patch("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(task_id: int) -> dict[str, Any]:
    task = find_task(task_id)
    if task["completed"]:
        return task
    return save_task(task | {"completed": True, "completed_at": datetime.now()})


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int) -> None:
    find_task(task_id)
    db.tasks_db = [task for task in db.tasks_db if task["id"] != task_id]
