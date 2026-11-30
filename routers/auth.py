
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from auth_utils import create_access_token, password_hash
from database import DbSession
from dependencies import CurrentUser
from models import User
from schemas_auth import PasswordChange, Token, UserCreate, UserResponse


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", status_code=201, response_model=UserResponse)
async def register(data: UserCreate, db: DbSession) -> User:
    encoded = await run_in_threadpool(password_hash.hash, data.password)
    user = User(nickname=data.nickname, email=data.email, hashed_password=encoded, role="user")
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(400, "Адрес или никнейм уже занят") from None
    await db.refresh(user)
    return user


@router.post("/login")
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession) -> Token:
    user = await db.scalar(select(User).where(User.email == form.username.strip().casefold()))
    if len(form.password) > 128:
        raise HTTPException(401, "Неверный адрес или пароль", headers={"WWW-Authenticate":"Bearer"})
    valid = await run_in_threadpool(
        password_hash.verify, form.password, user.hashed_password if user else DUMMY_HASH,
    )
    if user is None or not valid:
        raise HTTPException(401, "Неверный адрес или пароль", headers={"WWW-Authenticate":"Bearer"})
    return Token(access_token=create_access_token(user.id, user.hashed_password))


DUMMY_HASH = password_hash.hash("unused login timing value")


@router.get("/me", response_model=UserResponse)
async def me(user: CurrentUser) -> User:
    return user


@router.patch("/change-password")
async def change_password(data: PasswordChange, user: CurrentUser, db: DbSession) -> dict[str, str]:
    user = await db.scalar(select(User).where(User.id == user.id).with_for_update()
                           .execution_options(populate_existing=True))
    if user is None or not await run_in_threadpool(password_hash.verify, data.old_password, user.hashed_password):
        raise HTTPException(403, "Старый пароль неверен")
    user.hashed_password = await run_in_threadpool(password_hash.hash, data.new_password)
    await db.commit()
    return {"message":"Пароль изменён"}
