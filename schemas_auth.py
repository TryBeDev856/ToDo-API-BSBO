
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints, field_validator


Nickname = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=50)]
Password = Annotated[str, StringConstraints(min_length=8, max_length=128)]


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nickname: Nickname
    email: EmailStr
    password: Password

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.casefold()
        if len(value) > 100:
            raise ValueError("Адрес должен содержать не больше 100 символов")
        return value


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nickname: str
    email: EmailStr
    role: Literal["user", "admin"]


class UserWithTaskCount(UserResponse):
    task_count: int


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class PasswordChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    old_password: Password
    new_password: Password
