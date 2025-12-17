from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .alert_manager import AlertManager
from .tasks import check_mantenimiento_alerts


def create_scheduler(client, alerts: AlertManager) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_mantenimiento_alerts, "interval", minutes=10, args=[client, alerts])
    return scheduler
