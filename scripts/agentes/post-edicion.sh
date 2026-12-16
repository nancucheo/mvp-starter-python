#!/usr/bin/env bash
# Hook PostToolUse de los agentes (ADR-ST-009): después de editar Python en api/, aplica ruff format,
# ruff check --fix, mypy e import-linter (ADR-ST-012) dentro del contenedor api. Es ayuda: lo que obliga
# corre en el CI.
# Si el contenedor no está levantado (make up), no hace nada.
set -uo pipefail
entrada="$(cat)"
grep -Eq '"[^"]*api/[^"]*\.py"' <<<"$entrada" || exit 0
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 0
docker compose ps --status running --services 2>/dev/null | grep -qx api || exit 0

salida="$(docker compose exec -T api sh -c \
  'uv run ruff format --quiet . && uv run ruff check --fix --quiet . && uv run mypy --no-error-summary &&
   PYTHONPATH=src uv run lint-imports > /dev/null' 2>&1)"
codigo=$?
if [ $codigo -ne 0 ]; then
  echo "ruff, mypy o import-linter encontraron problemas en api/ (ADR-ST-009, ADR-ST-012):" >&2
  echo "$salida" >&2
  exit 2
fi
exit 0
