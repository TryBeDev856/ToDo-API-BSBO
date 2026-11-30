
from datetime import datetime, time, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import Select, or_, select

from database import DbSession
from deadlines import MOSCOW, QUADRANTS, days_until, priority
from dependencies import CurrentUser, visible_tasks
from models import Task
from schemas import TaskCreate, TaskResponse, TaskUpdate


router = APIRouter(prefix="/tasks", tags=["tasks"])


def response(task: Task, now: datetime) -> TaskResponse:
    days = days_until(task.deadline_at, now)
    if task.completed:
        message = "Задача выполнена"
    elif task.deadline_at is None:
        message = "Без дедлайна"
    elif task.deadline_at < now:
        message = "Задача просрочена"
    else:
        message = f"Дней до дедлайна: {days}"

    return TaskResponse(
        id=task.id, title=task.title, description=task.description,
        is_important=task.is_important, is_urgent=task.is_urgent, quadrant=task.quadrant,
        completed=task.completed, created_at=task.created_at, completed_at=task.completed_at,
        deadline_at=task.deadline_at, days_until_deadline=days, status_message=message, user_id=task.user_id,
    )


async def results(db: DbSession, query: Select[tuple[Task]], user: CurrentUser) -> list[TaskResponse]:
    tasks = (await db.scalars(visible_tasks(query, user).order_by(Task.id))).all()
    now = datetime.now(timezone.utc)
    return [response(task, now) for task in tasks]


async def find_task(db: DbSession, task_id: int, user: CurrentUser, *, for_update: bool = False) -> Task:
    query = visible_tasks(select(Task).where(Task.id == task_id), user)
    if for_update:
        query = query.with_for_update()
    task = await db.scalar(query)
    if task is None:
        raise HTTPException(404, "Задача не найдена")
    return task


@router.get("")
async def get_all_tasks(db: DbSession, user: CurrentUser) -> list[TaskResponse]:
    return await results(db, select(Task), user)


@router.post("", status_code=201)
async def create_task(task: TaskCreate, db: DbSession, user: CurrentUser) -> TaskResponse:
    now = datetime.now(timezone.utc)
    urgent, quadrant = priority(task.is_important, task.deadline_at, now)
    entry = Task(**task.model_dump(), is_urgent=urgent, quadrant=quadrant, user_id=user.id)
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return response(entry, now)


@router.get("/quadrant/{quadrant}")
async def get_tasks_by_quadrant(quadrant: str, db: DbSession, user: CurrentUser) -> list[TaskResponse]:
    if quadrant not in QUADRANTS.values():
        raise HTTPException(400, "Используйте квадранты Q1–Q4")
    return await results(db, select(Task).where(Task.quadrant == quadrant), user)


@router.get("/status/{status}")
async def get_tasks_by_status(status: str, db: DbSession, user: CurrentUser) -> list[TaskResponse]:
    if status not in {"pending", "completed"}:
        raise HTTPException(404, "Используйте completed или pending")
    return await results(db, select(Task).where(Task.completed == (status == "completed")), user)


@router.get("/search")
async def search_tasks(q: Annotated[str, Query(min_length=2)], db: DbSession, user: CurrentUser) -> list[TaskResponse]:
    keyword = q.strip()
    if len(keyword) < 2:
        raise HTTPException(422, "Введите минимум два символа без учёта крайних пробелов")
    query = select(Task).where(or_(Task.title.collate("und-x-icu").icontains(keyword, autoescape=True),
                                   Task.description.collate("und-x-icu").icontains(keyword, autoescape=True)))
    tasks = await results(db, query, user)
    if not tasks:
        raise HTTPException(404, "Задачи по запросу не найдены")
    return tasks


@router.get("/today")
async def get_tasks_due_today(db: DbSession, user: CurrentUser) -> list[TaskResponse]:
    day = datetime.now(MOSCOW).date()
    start = datetime.combine(day, time.min, tzinfo=MOSCOW)
    end = datetime.combine(day + timedelta(days=1), time.min, tzinfo=MOSCOW)
    return await results(db, select(Task).where(Task.deadline_at >= start, Task.deadline_at < end), user)


@router.get("/{task_id}")
async def get_task_by_id(task_id: int, db: DbSession, user: CurrentUser) -> TaskResponse:
    return response(await find_task(db, task_id, user), datetime.now(timezone.utc))


@router.put("/{task_id}")
async def update_task(task_id: int, changes: TaskUpdate, db: DbSession, user: CurrentUser) -> TaskResponse:
    task = await find_task(db, task_id, user, for_update=True)
    data = changes.model_dump(exclude_unset=True)
    now = datetime.now(timezone.utc)
    if "completed" in data and data["completed"] != task.completed:
        task.completed_at = now if data["completed"] else None
    for name, value in data.items():
        setattr(task, name, value)
    if {"deadline_at", "is_important"} & data.keys():
        task.is_urgent, task.quadrant = priority(task.is_important, task.deadline_at, now)
    await db.commit()
    return response(task, now)


@router.patch("/{task_id}/complete")
async def complete_task(task_id: int, db: DbSession, user: CurrentUser) -> TaskResponse:
    task = await find_task(db, task_id, user, for_update=True)
    now = datetime.now(timezone.utc)
    if not task.completed:
        task.completed = True
        task.completed_at = now
    await db.commit()
    return response(task, now)


@router.delete("/{task_id}")
async def delete_task(task_id: int, db: DbSession, user: CurrentUser) -> dict[str, str | int]:
    task = await find_task(db, task_id, user, for_update=True)
    deleted = {"message": "Задача успешно удалена", "id": task.id, "title": task.title}
    await db.delete(task)
    await db.commit()
    return deleted
