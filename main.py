
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database import DbSession, get_engine, init_db
from routers import stats, tasks
from scheduler import start_scheduler, update_task_urgency


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = get_engine()
    try:
        await init_db()
        await update_task_urgency()
        scheduler = start_scheduler()
        try:
            yield
        finally:
            scheduler.shutdown(wait=False)
    finally:
        await engine.dispose()


app = FastAPI(
    title="ToDo лист API",
    description="Управление задачами по матрице Эйзенхауэра",
    version="2.0.0",
    contact={"name": "Зюбин А. Д."},
    lifespan=lifespan,
)

app.include_router(tasks.router, prefix="/api/v2")
app.include_router(stats.router, prefix="/api/v2")


@app.get("/")
async def get_info() -> dict[str, str]:
    return {"message":"ToDo API", "version":app.version, "database":"PostgreSQL",
            "docs":"/docs", "redoc":"/redoc"}


@app.get("/health")
async def health(db: DbSession, response: Response) -> dict[str, str]:
    try:
        await db.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError):
        response.status_code = 503
        return {"status":"unavailable", "database":"disconnected"}
    return {"status":"healthy", "database":"connected"}
