
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.encoders import jsonable_encoder
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from auth_utils import signing_key
from database import DbSession, get_engine, init_db
from routers import admin, auth, stats, tasks
from scheduler import start_scheduler, update_task_urgency


@asynccontextmanager
async def lifespan(app: FastAPI):
    signing_key()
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
    version="2.1.0",
    contact={"name": "Зюбин А. Д."},
    lifespan=lifespan,
)

app.include_router(tasks.router, prefix="/api/v2")
app.include_router(stats.router, prefix="/api/v2")
app.include_router(auth.router, prefix="/api/v2")
app.include_router(admin.router, prefix="/api/v2")


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, error: RequestValidationError) -> Response:
    if request.url.path.startswith("/api/v2/auth/"):
        details = [
            {key: item[key] for key in ("loc", "msg", "type")}
            for item in error.errors()
        ]
        return JSONResponse(status_code=422, content={"detail": jsonable_encoder(details)})
    return await request_validation_exception_handler(request, error)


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
