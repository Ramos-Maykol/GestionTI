from __future__ import annotations

from fastapi import FastAPI

from app.database import init_db
from app.routers.mantenimientos import router as mantenimientos_router

app = FastAPI(title="Mantenimiento Service", version="0.1.0")


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()


@app.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(mantenimientos_router)
