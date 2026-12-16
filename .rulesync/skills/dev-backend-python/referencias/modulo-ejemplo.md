# Ejemplo: las cuatro capas de un módulo

Ilustrativo: los nombres, campos y SQL reales salen de la spec de cada change. Muestra cómo se conectan
dominio, repositorio, servicio y rutas (ADR-ST-012, ADR-ST-013). Verifica con `pywrangler dev` la conversión de
resultados (`to_py()`) y de la lista que recibe `batch()` antes de dar el código por bueno.

## `dominio/modelo.py` y `dominio/puertos.py` (Python puro)

```python
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True)
class Nota:
    id: int
    titulo: str
    estado: str
    creado: datetime


class RepositorioNotas(Protocol):
    async def obtener(self, nota_id: int) -> Nota | None: ...

    async def guardar_con_evento(self, nota: Nota, tipo_evento: str) -> None: ...
```

## `repositorio.py` (D1)

```python
from modulos.notas.dominio.modelo import Nota
from plataforma.d1 import BaseDeDatos


class RepositorioNotasD1:
    def __init__(self, db: BaseDeDatos) -> None:
        self._db = db

    async def obtener(self, nota_id: int) -> Nota | None:
        fila = await self._db.prepare("SELECT … FROM notas WHERE id = ?").bind(nota_id).first()
        return None if fila is None else _a_nota(fila.to_py())

    async def guardar_con_evento(self, nota: Nota, tipo_evento: str) -> None:
        # Una transacción: la nota y su evento, o nada (ADR-ST-013).
        ...
```

## `servicio.py` (no importa el repositorio)

```python
from modulos.notas.dominio.puertos import RepositorioNotas
from plataforma.reloj import Reloj


async def archivar_nota(repo: RepositorioNotas, reloj: Reloj, nota_id: int) -> Nota:
    nota = await repo.obtener(nota_id)
    ...  # reglas del dominio: transición válida, permisos
    await repo.guardar_con_evento(nuevo, "archivada")
    return nuevo
```

## `rutas.py` (arma el repositorio y llama al servicio)

```python
from fastapi import APIRouter

from modulos.notas import servicio
from modulos.notas.repositorio import RepositorioNotasD1
from plataforma.dependencias import BaseDeDatosDep, RelojDep

router = APIRouter(prefix="/api/notas", tags=["notas"])


@router.post("/{nota_id}/archivar")
async def archivar(nota_id: int, db: BaseDeDatosDep, reloj: RelojDep) -> NotaSalida:
    nota = await servicio.archivar_nota(RepositorioNotasD1(db), reloj, nota_id)
    return NotaSalida.desde(nota)
```
