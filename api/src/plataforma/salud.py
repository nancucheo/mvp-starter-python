"""Healthchecks de la API (ADR-ST-015): liveness y readiness, sin sesión.

El formato sigue el borrador IETF «Health Check Response Format for HTTP APIs»
(`application/health+json`): `status` es `pass` o `fail` y responde 200 o 503. Las fechas van en
ISO 8601, en UTC (ADR-ST-014). Nunca incluye la causa de una falla: queda en el log con su
ocurrencia.
"""

import traceback
import uuid
from http import HTTPStatus
from typing import Any, Literal

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import AwareDatetime, BaseModel, Field

from plataforma.dependencias import RelojDep, obtener_db
from plataforma.registro import registrar

Estado = Literal["pass", "fail"]


class RespuestaSalud(JSONResponse):
    """Respuesta con el tipo de medio del borrador IETF y sin caché."""

    media_type = "application/health+json"


class Chequeo(BaseModel):
    """El resultado de revisar un componente."""

    status: Estado
    component_type: str = Field(serialization_alias="componentType")
    time: AwareDatetime


class Salud(BaseModel):
    """Estado de la API: `pass` si todos los chequeos pasan."""

    status: Estado
    version: str
    checks: dict[str, list[Chequeo]]


router = APIRouter(prefix="/api", tags=["salud"])
RESPUESTAS: dict[int | str, dict[str, Any]] = {
    int(HTTPStatus.SERVICE_UNAVAILABLE): {"model": Salud, "description": "Un componente falla"}
}


def _responder(salud: Salud) -> RespuestaSalud:
    estado = HTTPStatus.OK if salud.status == "pass" else HTTPStatus.SERVICE_UNAVAILABLE
    return RespuestaSalud(
        salud.model_dump(mode="json", by_alias=True),
        status_code=estado,
        headers={"Cache-Control": "no-store"},
    )


@router.get(
    "/livez",
    response_model=Salud,
    response_class=RespuestaSalud,
    summary="Liveness: el Worker responde; no consulta D1",
)
async def livez(request: Request, reloj: RelojDep) -> RespuestaSalud:
    chequeo = Chequeo(status="pass", component_type="system", time=reloj.ahora())
    return _responder(
        Salud(status="pass", version=request.app.version, checks={"reloj": [chequeo]})
    )


@router.get(
    "/readyz",
    response_model=Salud,
    response_class=RespuestaSalud,
    responses=RESPUESTAS,
    summary="Readiness: el Worker y D1 responden",
)
async def readyz(request: Request, reloj: RelojDep) -> RespuestaSalud:
    estado: Estado = "pass"
    try:
        await obtener_db(request).prepare("SELECT 1").first()
    except Exception as error:  # noqa: BLE001 — cualquier falla de D1 es «no lista»
        estado = "fail"
        registrar(
            "error",
            "readiness: D1 no responde",
            ocurrencia__id=uuid.uuid4().hex,
            url__path=request.url.path,
            exception__type=type(error).__name__,
            exception__message=str(error),
            exception__stacktrace="".join(traceback.format_exception(error)),
        )
    chequeo = Chequeo(status=estado, component_type="datastore", time=reloj.ahora())
    return _responder(Salud(status=estado, version=request.app.version, checks={"d1": [chequeo]}))
