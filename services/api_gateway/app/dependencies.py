from __future__ import annotations

from fastapi import Depends, HTTPException, Request, status
from httpx import AsyncClient, HTTPError

from .config import get_settings

def get_http_client(request: Request) -> AsyncClient:
    client = getattr(request.app.state, "http_client", None)
    if client is None:
        raise RuntimeError("HTTP client no inicializado")
    return client


def get_authorization_header(request: Request) -> str:
    authorization = request.headers.get("Authorization")
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Se requiere token de acceso")
    return authorization


async def get_current_user(
    request: Request,
    client: AsyncClient = Depends(get_http_client),
) -> dict:
    authorization = get_authorization_header(request)
    try:
        response = await client.get(
            f"{get_settings().auth_service_url}/auth/me",
            headers={"Authorization": authorization},
        )
        if response.status_code == status.HTTP_401_UNAUTHORIZED:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido o expirado")
        response.raise_for_status()
    except HTTPError as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Error al validar autenticación") from exc

    return response.json()


def require_roles(*roles: str):
    async def role_checker(user: dict = Depends(get_current_user)) -> dict:
        role_names = {
            role.get("name")
            for role in user.get("roles", [])
            if isinstance(role, dict) and role.get("name")
        }
        if not role_names.intersection(roles):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permisos insuficientes")
        return user

    return role_checker
