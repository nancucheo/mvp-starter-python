"""Inicio de sesión para la matriz de permisos (ADR-ST-011).

El starter no trae sesión: cada producto la define (emulada, en base de datos o con un proveedor). Cuando
el producto agregue su sesión, reemplaza el cuerpo de `iniciar_sesion` por cómo se inicia sesión como una
persona de ejemplo en su API.
"""

from collections.abc import Callable

import pytest
from playwright.sync_api import APIRequestContext

IniciarSesion = Callable[[APIRequestContext, str], None]


def _sin_sesion_definida(contexto: APIRequestContext, persona: str) -> None:  # noqa: ARG001
    pytest.fail(
        f"La matriz pide iniciar sesión como {persona!r}, pero el producto todavía no define "
        "iniciar_sesion en tests/seguridad/conftest.py"
    )


@pytest.fixture
def iniciar_sesion() -> IniciarSesion:
    return _sin_sesion_definida
