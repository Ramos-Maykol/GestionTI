from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field


class MantenimientoBase(BaseModel):
    equipo_id: int
    tipo: str = Field(..., max_length=20)
    fecha_programada: date | None = None
    fecha_realizada: date | None = None
    costo: float | None = None
    descripcion: str | None = Field(default=None, max_length=255)
    estado: str = Field(default="pendiente", max_length=20)


class MantenimientoCreate(MantenimientoBase):
    pass


class MantenimientoRead(MantenimientoBase):
    id: int
    creado_en: datetime
    actualizado_en: datetime

    class Config:
        from_attributes = True
