"""Exporta el contrato OpenAPI (ADR-ST-010).

Uso: python -m principal.contrato ../docs/openapi.json
"""

import json
import sys
from pathlib import Path

from principal import crear_app


def exportar(destino: Path) -> None:
    contrato = json.dumps(crear_app().openapi(), ensure_ascii=False, indent=2)
    destino.write_text(contrato + "\n", encoding="utf-8")


if __name__ == "__main__":
    exportar(Path(sys.argv[1]))
