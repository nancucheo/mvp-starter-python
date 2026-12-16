"""Reloj inyectado (ADR-ST-011): nadie fuera de este archivo lee la hora del sistema.

Es Python puro, sin FastAPI, para que el dominio de cada módulo pueda importarlo (ADR-ST-012).
"""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol


class Reloj(Protocol):
    """Fuente de la hora actual, siempre con zona horaria."""

    def ahora(self) -> datetime: ...


@dataclass(frozen=True)
class RelojFijo:
    """Reloj que siempre da la misma hora: para pruebas y para el servicio `app` en modo e2e."""

    momento: datetime

    def __post_init__(self) -> None:
        if self.momento.tzinfo is None:
            raise ValueError("El reloj fijo necesita una hora con zona horaria")

    def ahora(self) -> datetime:
        return self.momento


class RelojDelSistema:
    """La hora real, en UTC. Es el único lugar del código que la lee."""

    def ahora(self) -> datetime:
        return datetime.now(UTC)
