from __future__ import annotations

from fastapi import FastAPI
from httpx import AsyncClient

from app.routers.agent import router as agent_router
from app.routers.auth import router as auth_router
from app.routers.equipos import router as equipos_router
from app.routers.mantenimientos import router as mantenimientos_router
from app.routers.proveedores import router as proveedores_router
from app.routers.reportes import router as reportes_router

app = FastAPI(title="API Gateway", version="0.1.0")


@app.on_event("startup")
async def startup_event() -> None:
    app.state.http_client = AsyncClient(timeout=10.0)


@app.on_event("shutdown")
async def shutdown_event() -> None:
    client: AsyncClient = app.state.http_client
    await client.aclose()


@app.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(equipos_router)
app.include_router(proveedores_router)
app.include_router(mantenimientos_router)
app.include_router(reportes_router)
app.include_router(agent_router)
app.include_router(auth_router)
