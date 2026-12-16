"""Recorre la matriz de permisos contra el Worker (ADR-ST-011). Un caso por fila del YAML."""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml
from playwright.sync_api import APIRequestContext, Playwright

IniciarSesion = Callable[[APIRequestContext, str], None]

MATRIZ = Path(__file__).with_name("matriz-permisos.yaml")
CASOS: list[dict[str, Any]] = yaml.safe_load(MATRIZ.read_text(encoding="utf-8"))["casos"] or []


@pytest.mark.skipif(not CASOS, reason="Matriz vacía: los casos llegan con los changes del producto")
@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_matriz_de_permisos(
    caso: dict[str, Any], playwright: Playwright, base_url: str, iniciar_sesion: IniciarSesion
) -> None:
    contexto = playwright.request.new_context(base_url=base_url)
    try:
        if caso.get("persona"):
            iniciar_sesion(contexto, caso["persona"])
        respuesta = contexto.fetch(caso["ruta"], method=caso["metodo"], data=caso.get("cuerpo"))
        assert respuesta.status == caso["esperado"], f"{caso['id']}: {caso['porque']}"
    finally:
        contexto.dispose()
