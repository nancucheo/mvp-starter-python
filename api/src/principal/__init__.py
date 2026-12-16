"""Raíz de composición (ADR-ST-012): une la plataforma con las rutas de cada módulo.

Es el único paquete que importa a la vez `plataforma` y `modulos`. Cada módulo expone su router en
su API pública (`modulos/<modulo>/__init__.py`) y se registra aquí con `include_router` cuando
llega su change de OpenSpec.
"""

from fastapi import FastAPI

from plataforma.aplicacion import crear_base


def crear_app() -> FastAPI:
    """La app completa: la base de la plataforma más las rutas de los módulos."""
    return crear_base()
