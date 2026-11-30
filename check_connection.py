
import argparse
import asyncio
from datetime import timezone
import sys

from sqlalchemy import func, select, text

from database import get_async_session, get_engine, init_db
from seed_tasks import QUADRANTS_BY_PRIORITY, tasks_db
from models import Task


EXTRA = (
    ("Подготовить отчёт", True, True),
    ("Составить план недели", True, False),
    ("Ответить на письмо", False, True),
    ("Посмотреть подборку", False, False),
)


async def check(seed: bool) -> None:
    engine = get_engine()
    try:
        async with engine.connect() as conn:
            result = (await conn.execute(text("SELECT 1"))).scalar_one()
            print(f"PostgreSQL: соединение установлено; SELECT 1 = {result}")
        await init_db()
        async for session in get_async_session():
            count = await session.scalar(select(func.count(Task.id)))
            if seed and count == 0:
                rows = [
                    Task(**({key: value for key, value in item.items() if key != "id"}
                           | {"created_at": item["created_at"].astimezone(timezone.utc)}))
                    for item in tasks_db
                ]
                rows.extend(Task(title=title, is_important=important, is_urgent=urgent,
                                 quadrant=QUADRANTS_BY_PRIORITY[important, urgent])
                            for title, important, urgent in EXTRA)
                session.add_all(rows)
                await session.commit()
                count = await session.scalar(select(func.count(Task.id)))
            print(f"Таблица tasks доступна; записей: {count}")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", action="store_true", help="Добавить 8 задач в пустую таблицу")
    try:
        asyncio.run(check(parser.parse_args().seed))
    except (ValueError, RuntimeError, OSError) as exc:
        sys.exit(f"Проверка соединения: {type(exc).__name__}. Проверьте DATABASE_URL и доступ к серверу.")
    except Exception as exc:
        sys.exit(f"Проверка соединения: {type(exc).__name__}. Проверьте доступ и права PostgreSQL.")
