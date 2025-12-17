from __future__ import annotations

from typing import Sequence

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_session
from ..models import Mantenimiento
from ..schemas import MantenimientoCreate, MantenimientoRead

router = APIRouter(prefix="/mantenimientos", tags=["mantenimientos"])


@router.get("", response_model=list[MantenimientoRead])
async def list_mantenimientos(session: AsyncSession = Depends(get_session)) -> Sequence[Mantenimiento]:
    result = await session.execute(select(Mantenimiento).order_by(Mantenimiento.id))
    return result.scalars().all()


@router.get("/{mantenimiento_id}", response_model=MantenimientoRead)
async def get_mantenimiento(
    mantenimiento_id: int, session: AsyncSession = Depends(get_session)
) -> Mantenimiento:
    mantenimiento = await session.get(Mantenimiento, mantenimiento_id)
    if not mantenimiento:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mantenimiento no encontrado")
    return mantenimiento


@router.post("", response_model=MantenimientoRead, status_code=status.HTTP_201_CREATED)
async def create_mantenimiento(
    mantenimiento_in: MantenimientoCreate,
    session: AsyncSession = Depends(get_session),
) -> Mantenimiento:
    mantenimiento = Mantenimiento(**mantenimiento_in.model_dump())
    session.add(mantenimiento)
    await session.commit()
    await session.refresh(mantenimiento)
    return mantenimiento


@router.put("/{mantenimiento_id}", response_model=MantenimientoRead)
async def update_mantenimiento(
    mantenimiento_id: int,
    mantenimiento_in: MantenimientoCreate,
    session: AsyncSession = Depends(get_session),
) -> Mantenimiento:
    mantenimiento = await session.get(Mantenimiento, mantenimiento_id)
    if not mantenimiento:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mantenimiento no encontrado")

    for field, value in mantenimiento_in.model_dump().items():
        setattr(mantenimiento, field, value)

    await session.commit()
    await session.refresh(mantenimiento)
    return mantenimiento


@router.delete(
    "/{mantenimiento_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
async def delete_mantenimiento(
    mantenimiento_id: int, session: AsyncSession = Depends(get_session)
) -> Response:
    mantenimiento = await session.get(Mantenimiento, mantenimiento_id)
    if not mantenimiento:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mantenimiento no encontrado")

    await session.delete(mantenimiento)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
