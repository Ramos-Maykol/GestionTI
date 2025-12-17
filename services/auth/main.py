from __future__ import annotations

from fastapi import FastAPI

from app.config import get_settings
from app.crud import create_role, create_user, get_role_by_name, get_user_by_username
from app.database import SessionLocal, init_db
from app.routers.auth import router as auth_router

app = FastAPI(title="Auth Service", version="0.1.0")


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()
    settings = get_settings()

    async with SessionLocal() as session:
        admin_role = await get_role_by_name(session, "admin")
        if admin_role is None:
            await create_role(session, name="admin", description="Administrador del sistema")

        worker_role = await get_role_by_name(session, "worker")
        if worker_role is None:
            await create_role(session, name="worker", description="Personal operativo")

        await session.commit()

    async with SessionLocal() as session:
        user = await get_user_by_username(session, settings.default_admin_username)
        if user is None:
            await create_user(
                session=session,
                username=settings.default_admin_username,
                password=settings.default_admin_password,
                full_name="Administrador Principal",
                role_names=["admin"],
            )
            await session.commit()


@app.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth_router)
