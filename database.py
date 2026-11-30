# Подключение PostgreSQL настраивается через локальный .env.
from collections.abc import AsyncIterator
from functools import lru_cache
from typing import Annotated
import os

from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import text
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


DbSession = Annotated[AsyncSession, Depends(get_async_session)]


async def init_db() -> None:
    import models
    async with get_engine().begin() as connection:
        await connection.run_sync(models.Task.metadata.create_all)
        await connection.execute(text(
            "ALTER TABLE tasks ADD COLUMN IF NOT EXISTS deadline_at TIMESTAMPTZ"
        ))
        await connection.execute(text(
            "UPDATE tasks SET is_urgent = FALSE, quadrant = "
            "CASE WHEN is_important THEN 'Q2' ELSE 'Q4' END "
            "WHERE deadline_at IS NULL AND (is_urgent OR quadrant IN ('Q1', 'Q3'))"
        ))
        await connection.execute(text(
            "ALTER TABLE tasks ADD COLUMN IF NOT EXISTS user_id INTEGER "
            "REFERENCES users(id) ON DELETE CASCADE"
        ))
        await connection.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_tasks_user_id ON tasks(user_id)"
        ))
