from __future__ import annotations

from datetime import datetime

import httpx

from .alert_manager import AlertManager
from .config import get_settings


async def check_mantenimiento_alerts(client: httpx.AsyncClient, alerts: AlertManager) -> None:
    settings = get_settings()

    response = await client.get(f"{settings.mantenimiento_service_url}/mantenimientos")
    response.raise_for_status()
    mantenimientos = response.json()

    pending = [mtto for mtto in mantenimientos if mtto.get("estado") == "pendiente"]
    if pending:
        alerts.add_alert(
            {
                "timestamp": datetime.utcnow().isoformat(),
                "type": "mantenimiento_pendiente",
                "details": {
                    "total_pendientes": len(pending),
                    "ejemplos": pending[:5],
                },
            }
        )
