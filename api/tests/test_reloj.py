"""Reloj inyectado (ADR-ST-011)."""

from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from principal import crear_app
from plataforma.reloj import RelojFijo

MOMENTO = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)


def test_reloj_fijo_da_siempre_la_misma_hora() -> None:
    reloj = RelojFijo(MOMENTO)
    assert reloj.ahora() == reloj.ahora() == MOMENTO


def test_reloj_fijo_exige_zona_horaria() -> None:
    with pytest.raises(ValueError, match="zona horaria"):
        RelojFijo(datetime(2026, 12, 1, 12, 0))


def _hora(respuesta) -> str:  # type: ignore[no-untyped-def]
    return str(respuesta.json()["checks"]["reloj"][0]["time"])


def test_livez_usa_el_reloj_fijo_del_entorno_del_worker() -> None:
    sin_entorno = TestClient(crear_app()).get("/api/livez")
    assert _hora(sin_entorno) != "2026-12-01T12:00:00Z"

    entorno = SimpleNamespace(RELOJ_FIJO="2026-12-01T12:00:00Z")
    app = crear_app()

    async def con_entorno(scope, receive, send):  # type: ignore[no-untyped-def]
        scope["env"] = entorno
        await app(scope, receive, send)

    respuesta = TestClient(con_entorno).get("/api/livez")
    # ISO 8601 en UTC con «Z» (ADR-ST-014).
    assert _hora(respuesta) == "2026-12-01T12:00:00Z"
