from __future__ import annotations

from fastapi import FastAPI

from app.database import init_db
from app.routers.proveedores import router as proveedores_router

app = FastAPI(title="Proveedores Service", version="0.1.0")


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()


@app.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(proveedores_router)
