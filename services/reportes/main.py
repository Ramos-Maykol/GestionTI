from __future__ import annotations

from fastapi import FastAPI
from httpx import AsyncClient

from app.routers.reportes import router as reportes_router

app = FastAPI(title="Reportes Service", version="0.1.0")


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


app.include_router(reportes_router)
