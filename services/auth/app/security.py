from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Sequence

from jose import JWTError, jwt
from passlib.context import CryptContext

from .config import get_settings

_pwd_context: CryptContext | None = None


def _get_pwd_context() -> CryptContext:
    global _pwd_context
    if _pwd_context is None:
        settings = get_settings()
        _pwd_context = CryptContext(
            schemes=["bcrypt"],
            deprecated="auto",
            bcrypt__rounds=settings.bcrypt_rounds,
        )
    return _pwd_context


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return _get_pwd_context().verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return _get_pwd_context().hash(password)


def create_access_token(subject: str, roles: Sequence[str], expires_delta: timedelta | None = None) -> str:
    settings = get_settings()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode = {"sub": subject, "roles": list(roles), "exp": expire}
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def decode_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError as exc:  # noqa: BLE001
        raise ValueError("Token inválido") from exc
