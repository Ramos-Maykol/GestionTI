from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from httpx import AsyncClient, HTTPError

from ..config import get_settings
from ..dependencies import get_current_user, get_http_client, require_roles

router = APIRouter(prefix="/mantenimientos", tags=["mantenimientos"])


def _base_url() -> str:
    return f"{get_settings().mantenimiento_service_url}/mantenimientos"


@router.get("")
async def list_mantenimientos(
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(get_current_user),
):
    try:
        response = await client.get(_base_url())
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/{mantenimiento_id}")
async def get_mantenimiento(
    mantenimiento_id: int,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(get_current_user),
):
    try:
        response = await client.get(f"{_base_url()}/{mantenimiento_id}")
        if response.status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mantenimiento no encontrado")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.post("")
async def create_mantenimiento(
    payload: dict,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(require_roles("admin", "worker")),
):
    try:
        response = await client.post(_base_url(), json=payload)
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.put("/{mantenimiento_id}")
async def update_mantenimiento(
    mantenimiento_id: int,
    payload: dict,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(require_roles("admin", "worker")),
):
    try:
        response = await client.put(f"{_base_url()}/{mantenimiento_id}", json=payload)
        if response.status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mantenimiento no encontrado")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.delete("/{mantenimiento_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_mantenimiento(
    mantenimiento_id: int,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(require_roles("admin")),
):
    try:
        response = await client.delete(f"{_base_url()}/{mantenimiento_id}")
        if response.status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mantenimiento no encontrado")
        response.raise_for_status()
        return None
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
