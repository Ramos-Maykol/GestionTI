from __future__ import annotations

from fastapi import FastAPI
from httpx import AsyncClient

from app.alert_manager import AlertManager
from app.scheduler import create_scheduler

app = FastAPI(title="Agent Service", version="0.1.0")


@app.on_event("startup")
async def startup_event() -> None:
    http_client = AsyncClient(timeout=10.0)
    alerts = AlertManager()
    scheduler = create_scheduler(http_client, alerts)
    scheduler.start()

    app.state.http_client = http_client
    app.state.alerts = alerts
    app.state.scheduler = scheduler


@app.on_event("shutdown")
async def shutdown_event() -> None:
    scheduler = app.state.scheduler
    scheduler.shutdown(wait=False)

    http_client: AsyncClient = app.state.http_client
    await http_client.aclose()


@app.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/alerts")
async def list_alerts() -> dict[str, list[dict]]:
    alerts: AlertManager = app.state.alerts
    return {"alerts": alerts.list_alerts()}
