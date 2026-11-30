
from fastapi import APIRouter
from sqlalchemy import func, select

from database import DbSession
from dependencies import Admin
from models import Task, User
from schemas_auth import UserWithTaskCount


router = APIRouter(prefix="/admin", tags=["administration"])


@router.get("/users")
async def get_users(db: DbSession, admin: Admin) -> list[UserWithTaskCount]:
    rows = await db.execute(select(User, func.count(Task.id))
                            .outerjoin(Task, Task.user_id == User.id)
                            .group_by(User.id).order_by(User.id))
    return [UserWithTaskCount(id=user.id, nickname=user.nickname, email=user.email,
                              role=user.role, task_count=count) for user, count in rows]
