from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, Field


class MovimientoBase(BaseModel):
    ubicacion_id: str | None = Field(default=None, max_length=100)
    responsable: str | None = Field(default=None, max_length=150)
    observaciones: str | None = Field(default=None, max_length=255)


class MovimientoCreate(MovimientoBase):
    fecha_movimiento: datetime | None = None


class MovimientoRead(MovimientoBase):
    id: int
    equipo_id: int
    fecha_movimiento: datetime

    class Config:
        from_attributes = True


class EquipoBase(BaseModel):
    codigo_inventario: str = Field(..., max_length=50)
    categoria: str = Field(..., max_length=100)
    nombre: str = Field(..., max_length=150)
    marca: str = Field(..., max_length=100)
    modelo: str | None = Field(default=None, max_length=100)
    serie: str | None = Field(default=None, max_length=120)
    proveedor_id: int | None = None
    fecha_compra: date | None = None
    costo: float | None = None
    garantia: str | None = Field(default=None, max_length=100)
    ubicacion_id: str | None = Field(default=None, max_length=100)
    estado_operativo: str = Field(default="operativo", max_length=50)
    estado_fisico: str = Field(default="bueno", max_length=50)


class EquipoCreate(EquipoBase):
    movimientos: list[MovimientoCreate] | None = None


class EquipoRead(EquipoBase):
    id: int
    movimientos: list[MovimientoRead] = Field(default_factory=list)

    class Config:
        from_attributes = True
