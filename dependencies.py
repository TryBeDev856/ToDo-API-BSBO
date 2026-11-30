
import hmac
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import Select

from auth_utils import credential_version, signing_key
from database import DbSession
from models import Task, User


oauth2 = OAuth2PasswordBearer(tokenUrl="/api/v2/auth/login")


def unauthorized() -> HTTPException:
    return HTTPException(401, "Требуется действительный токен", headers={"WWW-Authenticate": "Bearer"})


async def get_current_user(token: Annotated[str, Depends(oauth2)], db: DbSession) -> User:
    try:
        claims = jwt.decode(token, signing_key(), algorithms=["HS256"], issuer="todo-api",
                            options={"require": ["sub", "exp", "iat", "ver"]})
        user_id = int(claims["sub"])
        version = claims["ver"]
    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise unauthorized() from None
    user = await db.get(User, user_id)
    if user is None or not isinstance(version, str) or not hmac.compare_digest(
        version, credential_version(user.hashed_password)
    ):
        raise unauthorized()
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_current_admin(user: CurrentUser) -> User:
    if user.role != "admin":
        raise HTTPException(403, "Доступно только администратору")
    return user


Admin = Annotated[User, Depends(get_current_admin)]


def visible_tasks(query: Select, user: User) -> Select:
    if user.role == "admin":
        return query
    return query.where(Task.user_id == user.id)
