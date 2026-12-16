"""Tipos del binding de D1 (ADR-ST-013).

D1 no tiene conexiones ni pool: el Worker recibe un binding (`env.DB`) y cada consulta es una
llamada asíncrona. Estos protocolos describen la parte que usa el código, para tipar repositorios y
pruebas.
"""

from typing import Protocol, Self


class Sentencia(Protocol):
    """Sentencia preparada de D1. Sus resultados son objetos de JavaScript (`to_py()`)."""

    def bind(self, *valores: object) -> Self: ...

    async def first(self) -> object: ...

    async def run(self) -> object: ...

    async def all(self) -> object: ...


class BaseDeDatos(Protocol):
    """El binding `env.DB` del Worker."""

    def prepare(self, sql: str) -> Sentencia: ...
