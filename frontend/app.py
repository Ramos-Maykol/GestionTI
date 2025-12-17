from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Tuple

import requests
import streamlit as st

API_GATEWAY_URL = os.getenv("API_GATEWAY_URL", "http://api_gateway:8000").rstrip("/")
API_GATEWAY_FALLBACK_URL = os.getenv("API_GATEWAY_FALLBACK_URL", "http://localhost:8000").rstrip("/")

GATEWAY_URLS: List[str] = [API_GATEWAY_URL]
if API_GATEWAY_FALLBACK_URL and API_GATEWAY_FALLBACK_URL not in GATEWAY_URLS:
    GATEWAY_URLS.append(API_GATEWAY_FALLBACK_URL)


def init_session_state() -> None:
    defaults = {
        "auth_token": None,
        "auth_user": None,
        "active_page": "Dashboard",
        "roles_cache": None,
        "report_cache": {},
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
            body {background-color: #f5f7fb;}
            .main > div {padding-top: 1rem;}
            .metric-card {
                background: linear-gradient(135deg, #1f3c88 0%, #2e86de 100%);
                color: white;
                padding: 1.2rem;
                border-radius: 16px;
                box-shadow: 0 10px 24px rgba(0, 0, 0, 0.08);
            }
            .metric-card h3 {
                margin-bottom: 0.2rem;
                font-size: 0.95rem;
                font-weight: 500;
                opacity: 0.85;
            }
            .metric-card p {
                margin: 0;
                font-size: 2rem;
                font-weight: 700;
            }
            div[data-testid="stSidebar"] {
                background-color: #101935;
                color: white;
            }
            div[data-testid="stSidebar"] h2, div[data-testid="stSidebar"] h3, div[data-testid="stSidebar"] label {
                color: white;
            }
            div[data-testid="stSidebar"] .stButton button {
                background-color: rgba(255,255,255,0.1);
                color: white;
                border: 1px solid rgba(255,255,255,0.2);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _request_with_fallback(
    method: str,
    path: str,
    *,
    headers: Dict[str, str] | None = None,
    json: Dict[str, Any] | None = None,
    data: Dict[str, Any] | None = None,
) -> Tuple[requests.Response | None, str | None]:
    errors: List[str] = []
    for base_url in GATEWAY_URLS:
        url = f"{base_url}{path}"
        try:
            response = requests.request(
                method,
                url,
                timeout=10,
                headers=headers,
                json=json,
                data=data,
            )
            return response, None
        except requests.RequestException as exc:
            errors.append(f"{url} -> {exc}")
    return None, " | ".join(errors)


def api_request(
    method: str,
    path: str,
    *,
    json: Dict[str, Any] | None = None,
    data: Dict[str, Any] | None = None,
) -> tuple[Any | None, str | None]:
    headers: Dict[str, str] = {}
    token = st.session_state.get("auth_token")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    response, error = _request_with_fallback(
        method,
        path,
        headers=headers,
        json=json,
        data=data,
    )

    if error and response is None:
        return None, f"Error al comunicarse con el servidor: {error}"

    if response.status_code == 401:
        st.session_state.update({"auth_token": None, "auth_user": None})
        return None, "Sesión expirada. Inicia sesión nuevamente."

    try:
        response.raise_for_status()
    except requests.RequestException as exc:
        return None, f"Error al comunicarse con el servidor: {exc}"

    if response.content:
        return response.json(), None
    return None, None


def login(username: str, password: str) -> tuple[str | None, str | None]:
    response, error = _request_with_fallback(
        "post",
        "/auth/token",
        data={"username": username, "password": password},
    )

    if error and response is None:
        return None, f"No se pudo conectar con el servicio de autenticación: {error}"

    if response.status_code == 401:
        return None, "Credenciales inválidas. Verifica tu usuario y contraseña."

    try:
        response.raise_for_status()
        data = response.json()
        return data.get("access_token"), None
    except (requests.RequestException, ValueError) as exc:
        return None, f"Error al procesar la respuesta de autenticación: {exc}"


def fetch_current_user(token: str) -> tuple[dict | None, str | None]:
    response, error = _request_with_fallback(
        "get",
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    if error and response is None:
        return None, f"No se pudo obtener la información del usuario: {error}"

    if response.status_code == 401:
        return None, "Sesión inválida. Inicia sesión nuevamente."

    try:
        response.raise_for_status()
        return response.json(), None
    except requests.RequestException as exc:
        return None, f"No se pudo obtener la información del usuario: {exc}"


def fetch_pdf(path: str) -> tuple[bytes | None, Dict[str, str], str | None]:
    headers: Dict[str, str] = {}
    token = st.session_state.get("auth_token")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    response, error = _request_with_fallback(
        "get",
        path,
        headers=headers,
    )

    if error and response is None:
        return None, {}, f"Error al comunicarse con el servidor: {error}"

    if response.status_code == 401:
        st.session_state.update({"auth_token": None, "auth_user": None})
        return None, {}, "Sesión expirada. Inicia sesión nuevamente."

    try:
        response.raise_for_status()
    except requests.RequestException as exc:
        return None, {}, f"Error al descargar el reporte: {exc}"

    return response.content, dict(response.headers), None


def has_role(*roles: str) -> bool:
    user = st.session_state.get("auth_user") or {}
    user_roles = {
        role.get("name")
        for role in user.get("roles", [])
        if isinstance(role, dict)
    }
    return bool(user_roles.intersection(roles))


def render_metrics(metrics: dict[str, Any]) -> None:
    col1, col2, col3, col4 = st.columns(4)
    cards = [
        (col1, "Equipos totales", metrics.get("total_equipos", 0)),
        (col2, "Equipos operativos", metrics.get("equipos_operativos", 0)),
        (col3, "Mantenimientos", metrics.get("total_mantenimientos", 0)),
        (col4, "Mantenimientos pendientes", metrics.get("mantenimientos_pendientes", 0)),
    ]

    for column, title, value in cards:
        with column:
            st.markdown(
                f"""
                <div class="metric-card">
                    <h3>{title}</h3>
                    <p>{value}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_dashboard() -> None:
    st.subheader("Resumen ejecutivo")
    dashboard_data, error = api_request("get", "/reportes/dashboard")
    if error:
        st.error(error)
        return

    if isinstance(dashboard_data, dict):
        render_metrics(dashboard_data)
    else:
        st.info("No hay métricas disponibles todavía.")


def render_equipos() -> None:
    st.subheader("Inventario de equipos")
    equipos_data, equipos_error = api_request("get", "/equipos")
    if equipos_error:
        st.error(equipos_error)
    elif equipos_data:
        st.dataframe(equipos_data, use_container_width=True)
    else:
        st.info("No hay equipos registrados.")

    if not has_role("admin", "worker"):
        st.info("Solo los usuarios con rol Administrador o Técnico pueden registrar equipos.")
        return

    with st.expander("Registrar nuevo equipo", expanded=False):
        with st.form("form_crear_equipo"):
            col1, col2 = st.columns(2)
            with col1:
                codigo = st.text_input("Código de inventario")
                categoria = st.text_input("Categoría")
                nombre = st.text_input("Nombre")
                marca = st.text_input("Marca")
                modelo = st.text_input("Modelo", value="")
                serie = st.text_input("Serie", value="")
                proveedor_id = st.number_input("Proveedor ID", min_value=0, step=1)
            with col2:
                fecha_compra = st.date_input("Fecha de compra", value=None)
                costo = st.number_input("Costo", min_value=0.0, step=100.0)
                garantia = st.text_input("Garantía", value="")
                ubicacion_id = st.text_input("Ubicación", value="")
                estado_operativo = st.selectbox(
                    "Estado operativo", ["operativo", "inoperativo", "mantenimiento"]
                )
                estado_fisico = st.selectbox("Estado físico", ["bueno", "regular", "malo"])

            submitted = st.form_submit_button("Crear equipo")

            if submitted:
                payload = {
                    "codigo_inventario": codigo,
                    "categoria": categoria,
                    "nombre": nombre,
                    "marca": marca,
                    "modelo": modelo or None,
                    "serie": serie or None,
                    "proveedor_id": int(proveedor_id) if proveedor_id else None,
                    "fecha_compra": fecha_compra.isoformat() if fecha_compra else None,
                    "costo": costo or None,
                    "garantia": garantia or None,
                    "ubicacion_id": ubicacion_id or None,
                    "estado_operativo": estado_operativo,
                    "estado_fisico": estado_fisico,
                }

                result, error = api_request("post", "/equipos", json=payload)
                if error:
                    st.error(error)
                else:
                    st.success(f"Equipo creado: {result.get('codigo_inventario')}")


def render_proveedores() -> None:
    st.subheader("Proveedores y contratos")
    proveedores_data, proveedores_error = api_request("get", "/proveedores")
    if proveedores_error:
        st.error(proveedores_error)
    elif proveedores_data:
        st.dataframe(proveedores_data, use_container_width=True)
    else:
        st.info("No hay proveedores registrados.")

    if not has_role("admin"):
        st.info("Solo administradores pueden registrar proveedores y contratos.")
        return

    with st.expander("Registrar nuevo proveedor", expanded=False):
        with st.form("form_crear_proveedor"):
            razon_social = st.text_input("Razón social")
            ruc = st.text_input("RUC")
            contacto = st.text_input("Contacto", value="")
            descripcion_contrato = st.text_area("Descripción de contrato (opcional)", value="")
            monto_contrato = st.number_input("Monto del contrato", min_value=0.0, step=100.0)

            submitted = st.form_submit_button("Crear proveedor")

            if submitted:
                contratos = []
                if descripcion_contrato or monto_contrato:
                    contratos.append(
                        {
                            "descripcion": descripcion_contrato or None,
                            "monto": monto_contrato or None,
                        }
                    )

                payload = {
                    "razon_social": razon_social,
                    "ruc": ruc,
                    "contacto": contacto or None,
                    "contratos": contratos if contratos else None,
                }

                result, error = api_request("post", "/proveedores", json=payload)
                if error:
                    st.error(error)
                else:
                    st.success(f"Proveedor creado: {result.get('razon_social')}")


def render_mantenimientos() -> None:
    st.subheader("Gestión de mantenimientos")
    mantenimientos_data, mantenimientos_error = api_request("get", "/mantenimientos")
    if mantenimientos_error:
        st.error(mantenimientos_error)
    elif mantenimientos_data:
        st.dataframe(mantenimientos_data, use_container_width=True)
    else:
        st.info("No hay mantenimientos registrados.")

    if not has_role("admin", "worker"):
        st.info("Solo administradores o personal técnico pueden registrar mantenimientos.")
        return

    with st.expander("Registrar mantenimiento", expanded=False):
        with st.form("form_crear_mantenimiento"):
            equipo_id = st.number_input("ID de equipo", min_value=1, step=1)
            tipo = st.selectbox("Tipo", ["preventivo", "correctivo"])
            fecha_programada = st.date_input("Fecha programada", value=None)
            fecha_realizada = st.date_input("Fecha realizada", value=None)
            costo_mtto = st.number_input("Costo", min_value=0.0, step=100.0)
            descripcion_mtto = st.text_area("Descripción", value="")
            estado_mtto = st.selectbox("Estado", ["pendiente", "en progreso", "completado"])

            submitted = st.form_submit_button("Crear mantenimiento")

            if submitted:
                payload = {
                    "equipo_id": int(equipo_id),
                    "tipo": tipo,
                    "fecha_programada": fecha_programada.isoformat() if fecha_programada else None,
                    "fecha_realizada": fecha_realizada.isoformat() if fecha_realizada else None,
                    "costo": costo_mtto or None,
                    "descripcion": descripcion_mtto or None,
                    "estado": estado_mtto,
                }

                result, error = api_request("post", "/mantenimientos", json=payload)
                if error:
                    st.error(error)
                else:
                    st.success(f"Mantenimiento creado para equipo #{result.get('equipo_id')}")


def render_reportes() -> None:
    st.subheader("Reportes ejecutivos en PDF")
    if not has_role("admin", "worker"):
        st.info("Solo administradores o personal técnico pueden generar reportes.")
        return

    dashboard_data, dashboard_error = api_request("get", "/reportes/dashboard")
    if dashboard_error:
        st.error(dashboard_error)
    elif isinstance(dashboard_data, dict):
        render_metrics(dashboard_data)

    report_cache: Dict[str, Dict[str, Any]] = st.session_state.get("report_cache", {})

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Inventario de equipos")
        if st.button("Generar PDF de inventario", key="btn_pdf_inventario"):
            content, headers, error = fetch_pdf("/reportes/inventario/pdf")
            if error:
                report_cache["inventario"] = {"error": error}
            else:
                report_cache["inventario"] = {
                    "content": content,
                    "headers": headers,
                }
        _render_report_download(
            report_cache.get("inventario"),
            default_name="reporte_inventario.pdf",
            download_key="download_pdf_inventario",
        )

    with col2:
        st.markdown("#### Mantenimientos")
        if st.button("Generar PDF de mantenimientos", key="btn_pdf_mantenimientos"):
            content, headers, error = fetch_pdf("/reportes/mantenimientos/pdf")
            if error:
                report_cache["mantenimientos"] = {"error": error}
            else:
                report_cache["mantenimientos"] = {
                    "content": content,
                    "headers": headers,
                }
        _render_report_download(
            report_cache.get("mantenimientos"),
            default_name="reporte_mantenimientos.pdf",
            download_key="download_pdf_mantenimientos",
        )

    st.session_state["report_cache"] = report_cache


def render_alerts() -> None:
    st.subheader("Alertas inteligentes del agente")
    alerts_data, alerts_error = api_request("get", "/agent/alerts")
    if alerts_error:
        st.error(alerts_error)
        return

    if isinstance(alerts_data, dict) and alerts_data.get("alerts"):
        for alert in alerts_data["alerts"]:
            st.warning(
                f"[{alert.get('timestamp', 'N/A')}] {alert.get('type', 'alerta')} - {alert.get('details', {})}"
            )
    else:
        st.success("No hay alertas pendientes.")


def _render_report_download(entry: Dict[str, Any] | None, default_name: str, download_key: str) -> None:
    if not entry:
        st.caption("Genera el PDF para habilitar la descarga.")
        return

    if error := entry.get("error"):
        st.error(error)
        return

    content: Optional[bytes] = entry.get("content")
    headers: Dict[str, str] = entry.get("headers", {})
    if not content:
        st.warning("No se obtuvo contenido del reporte. Intenta generarlo nuevamente.")
        return

    filename = _resolve_filename(headers, default_name)
    st.download_button(
        label=f"Descargar {filename}",
        data=content,
        file_name=filename,
        mime="application/pdf",
        key=download_key,
    )


def _resolve_filename(headers: Dict[str, str], fallback: str) -> str:
    disposition = headers.get("content-disposition") or headers.get("Content-Disposition")
    if not disposition:
        return fallback

    parts = disposition.split("filename=")
    if len(parts) < 2:
        return fallback

    filename = parts[1].strip().strip('"').strip("'")
    if filename.lower().startswith("utf-8''"):
        filename = filename[7:]
    return filename or fallback


def render_user_admin() -> None:
    st.subheader("Administración de usuarios")
    roles_data, roles_error = api_request("get", "/auth/roles")
    if roles_error:
        st.error(roles_error)
        return

    available_roles = [role.get("name") for role in roles_data or []]
    with st.form("form_crear_usuario"):
        username = st.text_input("Usuario")
        full_name = st.text_input("Nombre completo")
        email = st.text_input("Correo institucional")
        password = st.text_input("Contraseña", type="password")
        selected_roles = st.multiselect("Roles", options=available_roles, default=["worker"])

        submitted = st.form_submit_button("Crear usuario")

        if submitted:
            payload = {
                "username": username,
                "full_name": full_name or None,
                "email": email or None,
                "password": password,
                "roles": selected_roles,
            }

            result, error = api_request("post", "/auth/users", json=payload)
            if error:
                st.error(error)
            else:
                st.success(f"Usuario creado: {result.get('username')}")


def render_login() -> None:
    st.title("Sistema de Gestión de Equipos de TI")
    st.markdown("## Iniciar sesión")
    with st.form("login_form"):
        username = st.text_input("Usuario")
        password = st.text_input("Contraseña", type="password")
        submitted = st.form_submit_button("Ingresar")

        if submitted:
            token, error = login(username, password)
            if error:
                st.error(error)
                return

            user, user_error = fetch_current_user(token)
            if user_error:
                st.error(user_error)
                return

            st.session_state.update(
                {
                    "auth_token": token,
                    "auth_user": user,
                    "active_page": "Dashboard",
                }
            )
            st.success(f"Bienvenido {user.get('full_name') or user.get('username')}!")
            st.experimental_rerun()


def render_sidebar() -> str:
    user = st.session_state.get("auth_user") or {}
    user_roles = [role.get("name") for role in user.get("roles", [])]

    with st.sidebar:
        st.markdown("## Universidad Pública")
        st.markdown(
            f"**{user.get('full_name') or user.get('username', 'Usuario')}**\n\n"
            f"Roles: {', '.join(user_roles) if user_roles else 'Sin roles definidos'}"
        )

        if st.button("Cerrar sesión", use_container_width=True):
            st.session_state.update(
                {
                    "auth_token": None,
                    "auth_user": None,
                    "active_page": "Dashboard",
                }
            )
            st.experimental_rerun()

        options = ["Dashboard", "Equipos", "Proveedores", "Mantenimientos", "Reportes", "Alertas"]
        if has_role("admin"):
            options.append("Administración de usuarios")

        current = st.session_state.get("active_page", "Dashboard")
        choice = st.radio("Navegación", options=options, index=options.index(current))
        st.session_state["active_page"] = choice
        st.markdown("---")
        st.caption("Sistema integral para la gestión del parque tecnológico institucional.")

    return st.session_state["active_page"]


def main() -> None:
    st.set_page_config(page_title="Gestión de Equipos TI", layout="wide")
    inject_styles()
    init_session_state()

    if not st.session_state.get("auth_token"):
        render_login()
        return

    page = render_sidebar()

    st.title("Gestión de Equipos de TI - Universidad")
    st.markdown("### Plataforma integral para operaciones, contratos y mantenimientos")

    if page == "Dashboard":
        render_dashboard()
    elif page == "Equipos":
        render_equipos()
    elif page == "Proveedores":
        render_proveedores()
    elif page == "Mantenimientos":
        render_mantenimientos()
    elif page == "Reportes":
        render_reportes()
    elif page == "Alertas":
        render_alerts()
    elif page == "Administración de usuarios":
        render_user_admin()


if __name__ == "__main__":
    main()
