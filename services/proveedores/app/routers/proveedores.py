from __future__ import annotations

from typing import Sequence

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_session
from ..models import Contrato, Proveedor
from ..schemas import ContratoCreate, ContratoRead, ProveedorCreate, ProveedorRead

router = APIRouter(prefix="/proveedores", tags=["proveedores"])


@router.get("", response_model=list[ProveedorRead])
async def list_proveedores(session: AsyncSession = Depends(get_session)) -> Sequence[Proveedor]:
    result = await session.execute(select(Proveedor).order_by(Proveedor.id))
    return result.scalars().unique().all()


@router.get("/{proveedor_id}", response_model=ProveedorRead)
async def get_proveedor(proveedor_id: int, session: AsyncSession = Depends(get_session)) -> Proveedor:
    proveedor = await session.get(Proveedor, proveedor_id)
    if not proveedor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proveedor no encontrado")
    return proveedor


@router.post("", response_model=ProveedorRead, status_code=status.HTTP_201_CREATED)
async def create_proveedor(
    proveedor_in: ProveedorCreate,
    session: AsyncSession = Depends(get_session),
) -> Proveedor:
    proveedor = Proveedor(**proveedor_in.model_dump(exclude={"contratos"}))

    if proveedor_in.contratos:
        for contrato_in in proveedor_in.contratos:
            contrato = Contrato(**contrato_in.model_dump(), proveedor=proveedor)
            session.add(contrato)

    session.add(proveedor)
    await session.commit()
    await session.refresh(proveedor)
    return proveedor


@router.post("/{proveedor_id}/contratos", response_model=ContratoRead, status_code=status.HTTP_201_CREATED)
async def registrar_contrato(
    proveedor_id: int,
    contrato_in: ContratoCreate,
    session: AsyncSession = Depends(get_session),
) -> Contrato:
    proveedor = await session.get(Proveedor, proveedor_id)
    if not proveedor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proveedor no encontrado")

    contrato = Contrato(**contrato_in.model_dump(), proveedor=proveedor)

    session.add(contrato)
    await session.commit()
    await session.refresh(contrato)
    return contrato
