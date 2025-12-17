from __future__ import annotations

from collections import deque
from typing import Any


class AlertManager:
    def __init__(self, max_alerts: int = 100) -> None:
        self._alerts: deque[dict[str, Any]] = deque(maxlen=max_alerts)

    def add_alert(self, alert: dict[str, Any]) -> None:
        self._alerts.appendleft(alert)

    def list_alerts(self) -> list[dict[str, Any]]:
        return list(self._alerts)

    def clear(self) -> None:
        self._alerts.clear()
