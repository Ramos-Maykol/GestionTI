from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class ContratoBase(BaseModel):
    fecha_inicio: date | None = None
    fecha_fin: date | None = None
    monto: float | None = None
    descripcion: str | None = Field(default=None, max_length=255)


class ContratoCreate(ContratoBase):
    pass


class ContratoRead(ContratoBase):
    id: int

    class Config:
        from_attributes = True


class ProveedorBase(BaseModel):
    razon_social: str = Field(..., max_length=200)
    ruc: str = Field(..., max_length=20)
    contacto: str | None = Field(default=None, max_length=200)


class ProveedorCreate(ProveedorBase):
    contratos: list[ContratoCreate] | None = None


class ProveedorRead(ProveedorBase):
    id: int
    contratos: list[ContratoRead] = Field(default_factory=list)

    class Config:
        from_attributes = True
