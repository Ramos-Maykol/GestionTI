from __future__ import annotations

from typing import Sequence

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_session
from ..models import Equipo, Movimiento
from ..schemas import EquipoCreate, EquipoRead, MovimientoCreate, MovimientoRead

router = APIRouter(prefix="/equipos", tags=["equipos"])


@router.get("", response_model=list[EquipoRead])
async def list_equipos(session: AsyncSession = Depends(get_session)) -> Sequence[Equipo]:
    result = await session.execute(select(Equipo).order_by(Equipo.id))
    return result.scalars().unique().all()


@router.get("/{equipo_id}", response_model=EquipoRead)
async def get_equipo(equipo_id: int, session: AsyncSession = Depends(get_session)) -> Equipo:
    equipo = await session.get(Equipo, equipo_id)
    if not equipo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipo no encontrado")
    return equipo


@router.post("", response_model=EquipoRead, status_code=status.HTTP_201_CREATED)
async def create_equipo(
    equipo_in: EquipoCreate,
    session: AsyncSession = Depends(get_session),
) -> Equipo:
    equipo = Equipo(**equipo_in.model_dump(exclude={"movimientos"}))

    if equipo_in.movimientos:
        for movimiento_in in equipo_in.movimientos:
            movimiento = Movimiento(**movimiento_in.model_dump(), equipo=equipo)
            session.add(movimiento)

    session.add(equipo)
    await session.commit()
    await session.refresh(equipo)
    return equipo


@router.post("/{equipo_id}/movimientos", response_model=MovimientoRead, status_code=status.HTTP_201_CREATED)
async def registrar_movimiento(
    equipo_id: int,
    movimiento_in: MovimientoCreate,
    session: AsyncSession = Depends(get_session),
) -> Movimiento:
    equipo = await session.get(Equipo, equipo_id)
    if not equipo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipo no encontrado")

    movimiento = Movimiento(**movimiento_in.model_dump(), equipo=equipo)

    session.add(movimiento)
    await session.commit()
    await session.refresh(movimiento)
    return movimiento
