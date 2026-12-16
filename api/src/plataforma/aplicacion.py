"""App FastAPI base: contrato bajo /api, errores, encabezados y salud (ADR-ST-010, ADR-ST-015)."""

from fastapi import FastAPI

from plataforma import salud
from plataforma.errores import instalar_manejadores
from plataforma.seguridad import instalar_encabezados


def crear_base() -> FastAPI:
    """Arma la app sin rutas de negocio; `principal/` le agrega las de cada módulo."""
    app = FastAPI(
        title="MVP Starter",
        version="0.1.0",
        # /openapi.json lo atiende el front en modo SPA: el contrato vive bajo /api.
        openapi_url="/api/openapi.json",
        docs_url=None,
        redoc_url=None,
    )
    instalar_encabezados(app)
    instalar_manejadores(app)
    app.include_router(salud.router)
    return app
