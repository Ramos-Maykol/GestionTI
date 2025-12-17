from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from ..crud import (
    authenticate_user,
    create_role,
    create_user,
    get_role_by_name,
    get_user_by_username,
    list_roles,
)
from ..dependencies import (
    get_current_active_user,
    get_db_session,
    require_roles,
)
from ..models import Role, User
from ..schemas import RoleCreate, RoleRead, Token, UserCreate, UserRead
from ..security import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> Token:
    user = await authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")

    access_token = create_access_token(
        subject=user.username,
        roles=[role.name for role in user.roles],
    )
    return Token(access_token=access_token)


@router.get("/me", response_model=UserRead)
async def read_users_me(current_user: Annotated[User, Depends(get_current_active_user)]) -> User:
    return current_user


@router.post("/roles", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
async def create_role_endpoint(
    role_in: RoleCreate,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    _: Annotated[User, Depends(require_roles("admin"))],
) -> Role:
    existing = await get_role_by_name(session, role_in.name)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El rol ya existe")

    role = await create_role(session, role_in.name, role_in.description)
    await session.commit()
    await session.refresh(role)
    return role


@router.get("/roles", response_model=list[RoleRead])
async def list_roles_endpoint(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    _: Annotated[User, Depends(require_roles("admin"))],
) -> list[Role]:
    roles = await list_roles(session)
    return list(roles)


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user_endpoint(
    user_in: UserCreate,
    session: Annotated[AsyncSession, Depends(get_db_session)],
    _: Annotated[User, Depends(require_roles("admin"))],
) -> User:
    existing = await get_user_by_username(session, user_in.username)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El usuario ya existe")

    user = await create_user(
        session=session,
        username=user_in.username,
        password=user_in.password,
        full_name=user_in.full_name,
        email=user_in.email,
        role_names=user_in.roles,
    )
    await session.commit()
    await session.refresh(user)
    return user
