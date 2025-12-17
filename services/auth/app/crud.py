from __future__ import annotations

from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Role, User
from .security import get_password_hash, verify_password


async def get_user_by_username(session: AsyncSession, username: str) -> User | None:
    result = await session.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()


async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
    return await session.get(User, user_id)


async def create_role(session: AsyncSession, name: str, description: str | None = None) -> Role:
    role = Role(name=name, description=description)
    session.add(role)
    await session.flush()
    return role


async def get_role_by_name(session: AsyncSession, name: str) -> Role | None:
    result = await session.execute(select(Role).where(Role.name == name))
    return result.scalar_one_or_none()


async def list_roles(session: AsyncSession) -> Sequence[Role]:
    result = await session.execute(select(Role).order_by(Role.name))
    return result.scalars().all()


async def create_user(
    session: AsyncSession,
    username: str,
    password: str,
    full_name: str | None = None,
    email: str | None = None,
    role_names: Sequence[str] | None = None,
) -> User:
    hashed_password = get_password_hash(password)
    user = User(
        username=username,
        full_name=full_name,
        email=email,
        hashed_password=hashed_password,
    )

    if role_names:
        roles = []
        for role_name in role_names:
            role = await get_role_by_name(session, role_name)
            if role:
                roles.append(role)
        user.roles = roles

    session.add(user)
    await session.flush()
    return user


async def authenticate_user(session: AsyncSession, username: str, password: str) -> User | None:
    user = await get_user_by_username(session, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user
