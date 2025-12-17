from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Equipo(Base):
    __tablename__ = "equipos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    codigo_inventario: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    categoria: Mapped[str] = mapped_column(String(100), nullable=False)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    marca: Mapped[str] = mapped_column(String(100), nullable=False)
    modelo: Mapped[str] = mapped_column(String(100), nullable=True)
    serie: Mapped[str] = mapped_column(String(120), nullable=True)
    proveedor_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fecha_compra: Mapped[date | None] = mapped_column(Date, nullable=True)
    costo: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    garantia: Mapped[str | None] = mapped_column(String(100), nullable=True)
    ubicacion_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    estado_operativo: Mapped[str] = mapped_column(String(50), nullable=False, default="operativo")
    estado_fisico: Mapped[str] = mapped_column(String(50), nullable=False, default="bueno")

    movimientos: Mapped[list[Movimiento]] = relationship(
        "Movimiento",
        back_populates="equipo",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class Movimiento(Base):
    __tablename__ = "movimientos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    equipo_id: Mapped[int] = mapped_column(ForeignKey("equipos.id"), nullable=False)
    fecha_movimiento: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    ubicacion_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    responsable: Mapped[str | None] = mapped_column(String(150), nullable=True)
    observaciones: Mapped[str | None] = mapped_column(String(255), nullable=True)

    equipo: Mapped[Equipo] = relationship("Equipo", back_populates="movimientos")
