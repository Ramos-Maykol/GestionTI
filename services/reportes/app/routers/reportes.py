from __future__ import annotations

from datetime import datetime
from io import BytesIO
from typing import Any, Iterable

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from fpdf import FPDF

from httpx import AsyncClient, HTTPError

from ..config import get_settings
from ..dependencies import get_http_client

router = APIRouter(prefix="/reportes", tags=["reportes"])


@router.get("/dashboard")
async def get_dashboard(client: AsyncClient = Depends(get_http_client)) -> dict:
    settings = get_settings()

    try:
        equipos = await _fetch_json(client, f"{settings.equipos_service_url}/equipos")
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Error al consultar equipos") from exc

    try:
        mantenimientos = await _fetch_json(client, f"{settings.mantenimiento_service_url}/mantenimientos")
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Error al consultar mantenimientos") from exc

    total_equipos = len(equipos)
    equipos_operativos = sum(1 for eq in equipos if eq.get("estado_operativo") == "operativo")
    total_mantenimientos = len(mantenimientos)
    mantenimiento_pendiente = sum(1 for mtto in mantenimientos if mtto.get("estado") == "pendiente")

    return {
        "timestamp": datetime.utcnow().isoformat(),
        "total_equipos": total_equipos,
        "equipos_operativos": equipos_operativos,
        "total_mantenimientos": total_mantenimientos,
        "mantenimientos_pendientes": mantenimiento_pendiente,
    }


@router.get("/inventario/pdf")
async def descargar_reporte_inventario(client: AsyncClient = Depends(get_http_client)) -> StreamingResponse:
    settings = get_settings()

    try:
        equipos = await _fetch_json(client, f"{settings.equipos_service_url}/equipos")
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Error al consultar equipos") from exc

    buffer = BytesIO()
    pdf = _crear_pdf("Reporte de Inventario de Equipos")
    pdf.set_font("Helvetica", size=10)
    pdf.multi_cell(0, 6, _latin("Resumen general"))
    pdf.ln(2)
    pdf.set_font("Helvetica", size=9)
    pdf.multi_cell(0, 5, _latin(f"Total de equipos: {len(equipos)}"))
    operativos = sum(1 for eq in equipos if eq.get("estado_operativo") == "operativo")
    pdf.multi_cell(0, 5, _latin(f"Equipos operativos: {operativos}"))
    pdf.multi_cell(0, 5, _latin(f"Equipos en mantenimiento: {sum(1 for eq in equipos if eq.get('estado_operativo') == 'mantenimiento')}"))
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, _latin("Detalle"), ln=1)
    pdf.set_font("Helvetica", size=9)

    for equipo in equipos:
        nombre = equipo.get("nombre", "Sin nombre")
        codigo = equipo.get("codigo_inventario", "-" )
        estado = equipo.get("estado_operativo", "-" )
        ubicacion = equipo.get("ubicacion_id") or "N/A"
        pdf.multi_cell(0, 5, _latin(f"[{codigo}] {nombre} - Estado: {estado} - Ubicación: {ubicacion}"))
        pdf.ln(1)

    buffer.write(pdf.output(dest="S").encode("latin1", "ignore"))
    buffer.seek(0)

    filename = "reporte_inventario.pdf"
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/mantenimientos/pdf")
async def descargar_reporte_mantenimientos(client: AsyncClient = Depends(get_http_client)) -> StreamingResponse:
    settings = get_settings()

    try:
        mantenimientos = await _fetch_json(client, f"{settings.mantenimiento_service_url}/mantenimientos")
    except HTTPError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Error al consultar mantenimientos") from exc

    pdf = _crear_pdf("Reporte de Mantenimientos")
    pdf.set_font("Helvetica", size=10)
    pdf.multi_cell(0, 6, _latin("Resumen general"))
    pdf.ln(2)

    estados = {"pendiente": 0, "en progreso": 0, "completado": 0}
    for mtto in mantenimientos:
        estado = (mtto.get("estado") or "").lower()
        if estado in estados:
            estados[estado] += 1

    pdf.set_font("Helvetica", size=9)
    total = len(mantenimientos)
    pdf.multi_cell(0, 5, _latin(f"Total de mantenimientos: {total}"))
    for estado, cantidad in estados.items():
        pdf.multi_cell(0, 5, _latin(f"{estado.capitalize()}: {cantidad}"))
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, _latin("Detalle"), ln=1)
    pdf.set_font("Helvetica", size=9)

    for mtto in mantenimientos:
        equipo_id = mtto.get("equipo_id", "-")
        tipo = mtto.get("tipo", "-")
        estado = mtto.get("estado", "-")
        fecha_programada = mtto.get("fecha_programada") or "Sin definir"
        descripcion = mtto.get("descripcion") or "Sin descripción"
        pdf.multi_cell(
            0,
            5,
            _latin(f"Equipo #{equipo_id} - {tipo.capitalize()} - Estado: {estado} - Programado: {fecha_programada}"),
        )
        pdf.multi_cell(0, 5, _latin(f"Descripción: {descripcion}"))
        pdf.ln(1)

    buffer = BytesIO()
    buffer.write(pdf.output(dest="S").encode("latin1", "ignore"))
    buffer.seek(0)

    filename = "reporte_mantenimientos.pdf"
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


async def _fetch_json(client: AsyncClient, url: str) -> list[dict[str, Any]]:
    response = await client.get(url)
    response.raise_for_status()
    payload = response.json()
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        return payload.get("data", []) if isinstance(payload.get("data"), list) else []
    return []


def _crear_pdf(titulo: str) -> FPDF:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 14)
    pdf.multi_cell(0, 10, _latin(titulo), align="C")
    pdf.ln(4)
    pdf.set_font("Helvetica", size=9)
    pdf.multi_cell(0, 5, _latin(f"Generado: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}"))
    pdf.ln(2)
    return pdf


def _latin(value: str | None) -> str:
    if not value:
        return ""
    return value.encode("latin1", "ignore").decode("latin1", "ignore")
