from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from httpx import AsyncClient, HTTPError

from ..config import get_settings
from ..dependencies import get_current_user, get_http_client, require_roles

router = APIRouter(prefix="/reportes", tags=["reportes"])


@router.get("/dashboard")
async def get_dashboard(
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(get_current_user),
):
    try:
        response = await client.get(f"{get_settings().reportes_service_url}/reportes/dashboard")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/inventario/pdf")
async def descargar_reporte_inventario(
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(require_roles("admin", "worker")),
):
    try:
        response = await client.get(
            f"{get_settings().reportes_service_url}/reportes/inventario/pdf",
            timeout=None,
        )
        response.raise_for_status()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    headers = {}
    disposition = response.headers.get("content-disposition")
    if disposition:
        headers["Content-Disposition"] = disposition

    return Response(content=response.content, media_type="application/pdf", headers=headers)


@router.get("/mantenimientos/pdf")
async def descargar_reporte_mantenimientos(
    client: AsyncClient = Depends(get_http_client),
    _: dict = Depends(require_roles("admin", "worker")),
):
    try:
        response = await client.get(
            f"{get_settings().reportes_service_url}/reportes/mantenimientos/pdf",
            timeout=None,
        )
        response.raise_for_status()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    headers = {}
    disposition = response.headers.get("content-disposition")
    if disposition:
        headers["Content-Disposition"] = disposition

    return Response(content=response.content, media_type="application/pdf", headers=headers)
