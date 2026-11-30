# Главный файл приложения
from typing import Any

from fastapi import FastAPI

from routers import stats, tasks

app = FastAPI(
    title="ToDo лист API",
    description="API для управления задачами с использованием матрицы Эйзенхауэра",
    version="1.0.0",
    contact={"name": "Зюбин А. Д."},
)

# Сначала статический /tasks/stats, затем роутер с /tasks/{task_id}.
app.include_router(stats.router)
app.include_router(tasks.router)


@app.get("/")
async def get_info() -> dict[str, Any]:
    return {
        "message": "Привет, студент!",
        "api_title": app.title,
        "api_description": app.description,
        "api_version": app.version,
        "api_author": app.contact["name"],
    }
