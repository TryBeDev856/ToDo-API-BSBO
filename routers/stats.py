from typing import Any

from fastapi import APIRouter

from . import tasks


router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/stats")
async def get_tasks_stats() -> dict[str, Any]:
    by_quadrant = dict.fromkeys(tasks.QUADRANTS, 0)
    by_status = {"completed": 0, "pending": 0}
    tasks_db = tasks.tasks_db
    for task in tasks_db:
        by_quadrant[task["quadrant"]] += 1
        status = "completed" if task["completed"] else "pending"
        by_status[status] += 1
    return {
        "total_tasks": len(tasks_db),
        "by_quadrant": by_quadrant,
        "by_status": by_status,
    }
