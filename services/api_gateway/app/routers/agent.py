from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from httpx import AsyncClient, HTTPError

from ..config import get_settings
from ..dependencies import get_http_client

router = APIRouter(prefix="/agent", tags=["agent"])


@router.get("/alerts")
async def list_alerts(client: AsyncClient = Depends(get_http_client)):
    try:
        response = await client.get(f"{get_settings().agent_service_url}/alerts")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.get("/health")
async def agent_health(client: AsyncClient = Depends(get_http_client)):
    try:
        response = await client.get(f"{get_settings().agent_service_url}/health")
        response.raise_for_status()
        return response.json()
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
