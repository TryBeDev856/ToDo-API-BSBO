from datetime import datetime
from typing import Any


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


# Подключение PostgreSQL настраивается через локальный .env.
from collections.abc import AsyncIterator
from functools import lru_cache
import os

from dotenv import load_dotenv
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase


load_dotenv()


class Base(DeclarativeBase):
    pass


@lru_cache(maxsize=1)
def get_engine() -> AsyncEngine:
    configured = os.environ.get("DATABASE_URL")
    if not configured:
        raise RuntimeError("Укажите DATABASE_URL в локальном .env")
    url = make_url(configured)
    if url.get_backend_name() not in {"postgres", "postgresql"}:
        raise ValueError("DATABASE_URL должна указывать на PostgreSQL")
    url = url.set(drivername="postgresql+asyncpg")
    sslmode = url.query.get("sslmode")
    args = {"timeout": 10}
    if sslmode:
        url = url.difference_update_query(["sslmode"])
        args["ssl"] = sslmode
    return create_async_engine(url, pool_pre_ping=True, connect_args=args)


async def get_async_session() -> AsyncIterator[AsyncSession]:
    factory = async_sessionmaker(get_engine(), expire_on_commit=False)
    async with factory() as session:
        yield session


async def init_db() -> None:
    import models
    async with get_engine().begin() as connection:
        await connection.run_sync(models.Base.metadata.create_all)
