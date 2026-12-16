"""Encabezados de seguridad de la API (ADR-ST-010; avisos de ZAP en el spike de sd-test)."""

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response

ENCABEZADOS_API = {
    "X-Content-Type-Options": "nosniff",
    "Cross-Origin-Resource-Policy": "same-origin",
}


def instalar_encabezados(app: FastAPI) -> None:
    """Agrega los encabezados de seguridad a toda respuesta de la API."""

    @app.middleware("http")
    async def encabezados(
        request: Request, siguiente: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        respuesta = await siguiente(request)
        respuesta.headers.update(ENCABEZADOS_API)
        return respuesta
