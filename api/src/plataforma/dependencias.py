"""Dependencias de FastAPI que comparten las rutas de todos los módulos (ADR-ST-012)."""

from datetime import datetime
from typing import Annotated, cast

from fastapi import Depends, Request

from plataforma.d1 import BaseDeDatos
from plataforma.reloj import Reloj, RelojDelSistema, RelojFijo


def obtener_reloj(request: Request) -> Reloj:
    """Reloj de la request (ADR-ST-011): fijo si el Worker trae RELOJ_FIJO; si no, el del sistema.

    RELOJ_FIJO es una fecha ISO 8601 con zona horaria, por ejemplo 2026-12-01T12:00:00Z.
    """
    entorno = request.scope.get("env")
    valor = getattr(entorno, "RELOJ_FIJO", None) if entorno is not None else None
    if valor:
        return RelojFijo(datetime.fromisoformat(str(valor)))
    return RelojDelSistema()


def obtener_db(request: Request) -> BaseDeDatos:
    """El binding de D1 del Worker (ADR-ST-013). Sin binding es un error de configuración."""
    entorno = request.scope.get("env")
    db = getattr(entorno, "DB", None) if entorno is not None else None
    if db is None:
        raise RuntimeError("El Worker no tiene el binding DB de D1")
    return cast(BaseDeDatos, db)


RelojDep = Annotated[Reloj, Depends(obtener_reloj)]
BaseDeDatosDep = Annotated[BaseDeDatos, Depends(obtener_db)]
