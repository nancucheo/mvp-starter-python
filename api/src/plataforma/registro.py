"""Logs estructurados en JSON (ADR-ST-010).

Workers Logs lee cada línea JSON que se escribe con print() y anida las claves con punto
(por ejemplo `exception.type`). Solo se escriben los campos de la lista blanca.
"""

import json
from typing import Any

CAMPOS_PERMITIDOS = frozenset(
    {
        "level",
        "message",
        "ocurrencia.id",
        "http.request.method",
        "url.path",
        "http.response.status_code",
        "usuario.id",
        "exception.type",
        "exception.message",
        "exception.stacktrace",
    }
)
LARGO_MAXIMO = 4000


def registrar(nivel: str, mensaje: str, **campos: Any) -> None:
    """Escribe una línea de log JSON con los campos permitidos; el resto se descarta."""
    registro: dict[str, Any] = {"level": nivel, "message": mensaje}
    for clave, valor in campos.items():
        nombre = clave.replace("__", ".")
        if nombre in CAMPOS_PERMITIDOS:
            registro[nombre] = str(valor)[:LARGO_MAXIMO] if isinstance(valor, str) else valor
    print(json.dumps(registro, ensure_ascii=False))
