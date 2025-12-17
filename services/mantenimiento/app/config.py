from __future__ import annotations

import os
from functools import lru_cache


class Settings:
    database_url: str

    def __init__(self) -> None:
        self.database_url = os.getenv(
            "DATABASE_URL",
            "postgresql+asyncpg://postgres:postgres@db:5432/sistema_ti",
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
