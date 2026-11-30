
import logging
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select

from database import get_async_session
from deadlines import MOSCOW, priority
from models import Task


logger = logging.getLogger("uvicorn.error")


async def update_task_urgency() -> int:
    now = datetime.now(timezone.utc)
    async for db in get_async_session():
        tasks = (await db.scalars(select(Task).where(Task.completed.is_(False))
                                 .with_for_update(skip_locked=True))).all()
        changed = 0
        for task in tasks:
            calculated = priority(task.is_important, task.deadline_at, now)
            if (task.is_urgent, task.quadrant) != calculated:
                task.is_urgent, task.quadrant = calculated
                changed += 1
        await db.commit()
        logger.info("Пересчёт срочности: проверено %d, обновлено %d", len(tasks), changed)
        return changed
    return 0


def start_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone=MOSCOW)
    scheduler.add_job(update_task_urgency, "cron", hour=9, minute=0,
                      id="update_urgency", max_instances=1, coalesce=True)
    scheduler.start()
    return scheduler
