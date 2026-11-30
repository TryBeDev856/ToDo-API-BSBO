from typing import Any

from fastapi import APIRouter

import database as db


router = APIRouter(prefix="/stats", tags=["statistics"])


@router.get("")
async def get_tasks_stats() -> dict[str, Any]:
    by_quadrant = dict.fromkeys(db.QUADRANTS, 0)
    by_status = {"completed": 0, "pending": 0}
    tasks_db = db.tasks_db
    for task in tasks_db:
        by_quadrant[task["quadrant"]] += 1
        status = "completed" if task["completed"] else "pending"
        by_status[status] += 1
    return {
        "total_tasks": len(tasks_db),
        "by_quadrant": by_quadrant,
        "by_status": by_status,
    }
