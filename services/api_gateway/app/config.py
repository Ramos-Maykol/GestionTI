from __future__ import annotations

from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    equipos_service_url: str = Field(
        default="http://equipos_service:8001",
        env="EQUIPOS_SERVICE_URL",
    )
    proveedores_service_url: str = Field(
        default="http://proveedores_service:8002",
        env="PROVEEDORES_SERVICE_URL",
    )
    mantenimiento_service_url: str = Field(
        default="http://mantenimiento_service:8003",
        env="MANTENIMIENTO_SERVICE_URL",
    )
    reportes_service_url: str = Field(
        default="http://reportes_service:8004",
        env="REPORTES_SERVICE_URL",
    )
    agent_service_url: str = Field(
        default="http://agent_service:8005",
        env="AGENT_SERVICE_URL",
    )
    auth_service_url: str = Field(
        default="http://auth_service:8006",
        env="AUTH_SERVICE_URL",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
