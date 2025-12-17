from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from httpx import AsyncClient, HTTPError

from ..config import get_settings
from ..dependencies import get_current_user, get_http_client, require_roles

router = APIRouter(prefix="/equipos", tags=["equipos"])


@router.get("")
async def list_equipos(
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(get_current_user),
):
    try:
        response = await client.get(f"{get_settings().equipos_service_url}/equipos")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/{equipo_id}")
async def get_equipo(
    equipo_id: int,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(get_current_user),
):
    try:
        response = await client.get(f"{get_settings().equipos_service_url}/equipos/{equipo_id}")
        if response.status_code == status.HTTP_404_NOT_FOUND:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipo no encontrado")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.post("")
async def create_equipo(
    payload: dict,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(require_roles("admin", "worker")),
):
    try:
        response = await client.post(f"{get_settings().equipos_service_url}/equipos", json=payload)
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.post("/{equipo_id}/movimientos")
async def registrar_movimiento(
    equipo_id: int,
    payload: dict,
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(require_roles("admin", "worker")),
):
    try:
        response = await client.post(
            f"{get_settings().equipos_service_url}/equipos/{equipo_id}/movimientos", json=payload
        )
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
