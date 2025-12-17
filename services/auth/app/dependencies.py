from __future__ import annotations

from typing import Annotated, Sequence

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession

from .config import get_settings
from .crud import authenticate_user, get_role_by_name, get_user_by_username
from .database import get_session
from .models import Role, User
from .schemas import TokenPayload
from .security import create_access_token, decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


async def get_db_session() -> AsyncSession:
    async for session in get_session():
        yield session


async def authenticate_credentials(
    username: str,
    password: str,
    session: AsyncSession,
) -> User:
    user = await authenticate_user(session, username, password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")
    return user


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> User:
    settings = get_settings()
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido o expirado",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_token(token)
        token_data = TokenPayload(**payload)
    except (ValueError, JWTError):  # noqa: PERF203
        raise credentials_exception from None

    user = await get_user_by_username(session, token_data.sub)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario inactivo")
    return current_user


def require_roles(*roles: str):
    async def role_checker(user: Annotated[User, Depends(get_current_active_user)]) -> User:
        user_roles = {role.name for role in user.roles}
        if not user_roles.intersection(roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permisos insuficientes")
        return user

    return role_checker
