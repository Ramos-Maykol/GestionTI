from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    equipos_service_url: str = Field(default="http://equipos_service:8001", env="EQUIPOS_SERVICE_URL")
    mantenimiento_service_url: str = Field(
        default="http://mantenimiento_service:8003", env="MANTENIMIENTO_SERVICE_URL"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
