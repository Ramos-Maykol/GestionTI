from __future__ import annotations

from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Proveedor(Base):
    __tablename__ = "proveedores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    razon_social: Mapped[str] = mapped_column(String(200), nullable=False)
    ruc: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    contacto: Mapped[str | None] = mapped_column(String(200), nullable=True)

    contratos: Mapped[list[Contrato]] = relationship(
        "Contrato",
        back_populates="proveedor",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class Contrato(Base):
    __tablename__ = "contratos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    proveedor_id: Mapped[int] = mapped_column(ForeignKey("proveedores.id"), nullable=False)
    fecha_inicio: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    monto: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(String(255), nullable=True)

    proveedor: Mapped[Proveedor] = relationship("Proveedor", back_populates="contratos")
