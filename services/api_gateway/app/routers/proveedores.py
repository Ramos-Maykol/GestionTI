from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from httpx import AsyncClient, HTTPError

from ..config import get_settings
from ..dependencies import get_current_user, get_http_client, require_roles

router = APIRouter(prefix="/proveedores", tags=["proveedores"])


@router.get("")
async def list_proveedores(
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(get_current_user),
):
    try:
        response = await client.get(f"{get_settings().proveedores_service_url}/proveedores")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/{proveedor_id}")
async def get_proveedor(
    proveedor_id: int,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(get_current_user),
):
    try:
        response = await client.get(f"{get_settings().proveedores_service_url}/proveedores/{proveedor_id}")
        if response.status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proveedor no encontrado")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.post("")
async def create_proveedor(
    payload: dict,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(require_roles("admin")),
):
    try:
        response = await client.post(
            f"{get_settings().proveedores_service_url}/proveedores",
            json=payload,
        )
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.post("/{proveedor_id}/contratos")
async def registrar_contrato(
    proveedor_id: int,
    payload: dict,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(require_roles("admin")),
):
    try:
        response = await client.post(
            f"{get_settings().proveedores_service_url}/proveedores/{proveedor_id}/contratos",
            json=payload,
        )
        if response.status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proveedor no encontrado")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
