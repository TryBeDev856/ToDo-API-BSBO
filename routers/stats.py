
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter
from sqlalchemy import func, select

from database import DbSession
from deadlines import QUADRANTS, days_until
from models import Task
from schemas import DeadlineRow


router = APIRouter(prefix="/stats", tags=["statistics"])


@router.get("")
async def get_tasks_stats(db: DbSession) -> dict[str, Any]:
    grouped = await db.execute(select(Task.quadrant, Task.completed, func.count()).group_by(
        Task.quadrant, Task.completed))
    by_quadrant = dict.fromkeys(QUADRANTS.values(), 0)
    by_status = {"completed": 0, "pending": 0}
    for quadrant, completed, count in grouped:
        by_quadrant[quadrant] += count
        by_status["completed" if completed else "pending"] += count
    return {"total_tasks": sum(by_status.values()), "by_quadrant": by_quadrant, "by_status": by_status}


@router.get("/deadlines")
async def get_deadlines(db: DbSession) -> list[DeadlineRow]:
    now = datetime.now(timezone.utc)
    stored = (await db.scalars(select(Task).where(Task.completed.is_(False), Task.deadline_at.is_not(None))
                              .order_by(Task.deadline_at, Task.id))).all()
    return [
        DeadlineRow(title=task.title, description=task.description, created_at=task.created_at,
                    deadline_at=deadline, days_until_deadline=days_until(deadline, now))
        for task in stored if (deadline := task.deadline_at) is not None
    ]


@router.get("/timing")
async def get_timing_stats(db: DbSession) -> dict[str, int]:
    now = datetime.now(timezone.utc)
    pending = Task.completed.is_(False)
    completed = Task.completed.is_(True)
    result = await db.execute(select(
        func.count().filter(completed, Task.completed_at <= Task.deadline_at).label("completed_on_time"),
        func.count().filter(completed, Task.completed_at > Task.deadline_at).label("completed_late"),
        func.count().filter(pending, Task.deadline_at >= now).label("on_plan_pending"),
        func.count().filter(pending, Task.deadline_at < now).label("overtime_pending"),
    ).select_from(Task))
    return dict(result.mappings().one())
