
from datetime import datetime, timedelta, timezone
from functools import lru_cache
import hashlib
import os

import jwt
from pwdlib import PasswordHash


@lru_cache(maxsize=1)
def signing_key() -> str:
    key = os.getenv("SECRET_KEY", "")
    if len(key.encode()) < 32:
        raise RuntimeError("Укажите SECRET_KEY длиной от 32 байт в локальном .env")
    return key


password_hash = PasswordHash.recommended()


def credential_version(encoded_password: str) -> str:
    return hashlib.sha256(encoded_password.encode()).hexdigest()


def create_access_token(user_id: int, encoded_password: str) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode({
        "sub": str(user_id), "iat": now, "exp": now + timedelta(hours=1),
        "iss": "todo-api", "ver": credential_version(encoded_password),
    }, signing_key(), algorithm="HS256")
