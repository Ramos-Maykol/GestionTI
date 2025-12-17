from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from httpx import AsyncClient, HTTPError

from ..config import get_settings
from ..dependencies import (
    get_authorization_header,
    get_http_client,
    require_roles,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token")
async def proxy_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    client: Annotated[AsyncClient, Depends(get_http_client)],
):
    try:
        response = await client.post(
            f"{get_settings().auth_service_url}/auth/token",
            data={
                "username": form_data.username,
                "password": form_data.password,
                "grant_type": form_data.grant_type or "password",
                "scope": " ".join(form_data.scopes or []),
                "client_id": form_data.client_id,
                "client_secret": form_data.client_secret,
            },
        )
    except HTTPError as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Error en auth service") from exc

    if response.status_code >= 400:
        raise HTTPException(
            status_code=response.status_code,
            detail=_extract_detail(response),
        )

    return response.json()


@router.get("/me")
async def proxy_me(
    client: Annotated[AsyncClient, Depends(get_http_client)],
    authorization: str = Depends(get_authorization_header),
):
    try:
        response = await client.get(
            f"{get_settings().auth_service_url}/auth/me",
            headers={"Authorization": authorization},
        )
    except HTTPError as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Error en auth service") from exc

    if response.status_code >= 400:
        raise HTTPException(status_code=response.status_code, detail=_extract_detail(response))

    return response.json()


@router.post("/users")
async def proxy_create_user(
    payload: dict,
    client: Annotated[AsyncClient, Depends(get_http_client)],
    _: dict = Depends(require_roles("admin")),
    authorization: str = Depends(get_authorization_header),
):
    try:
        response = await client.post(
            f"{get_settings().auth_service_url}/auth/users",
            json=payload,
            headers={"Authorization": authorization},
        )
    except HTTPError as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Error en auth service") from exc

    if response.status_code >= 400:
        raise HTTPException(status_code=response.status_code, detail=_extract_detail(response))

    return response.json()


@router.get("/roles")
async def proxy_list_roles(
    client: Annotated[AsyncClient, Depends(get_http_client)],
    _: dict = Depends(require_roles("admin")),
    authorization: str = Depends(get_authorization_header),
):
    try:
        response = await client.get(
            f"{get_settings().auth_service_url}/auth/roles",
            headers={"Authorization": authorization},
        )
    except HTTPError as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Error en auth service") from exc

    if response.status_code >= 400:
        raise HTTPException(status_code=response.status_code, detail=_extract_detail(response))

    return response.json()


def _extract_detail(response) -> str | dict:
    try:
        payload = response.json()
        if isinstance(payload, dict) and "detail" in payload:
            return payload["detail"]
        return payload
    except ValueError:
        return response.text
