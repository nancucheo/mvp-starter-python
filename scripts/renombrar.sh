#!/usr/bin/env bash
# Cambia el nombre del starter por el del producto (ADR-ST-017). Uso: make renombrar NOMBRE=mi-producto
# Corre una sola vez, al crear el producto desde la plantilla y antes del primer `make up`.
# Usa perl (viene con macOS y con Linux) para no depender de las diferencias de `sed -i`.
set -euo pipefail

nombre="${1:-}"
titulo="${2:-}"

if [[ ! "$nombre" =~ ^[a-z][a-z0-9-]*$ ]]; then
  echo "NOMBRE debe ir en minúsculas, con letras, números y guiones (por ejemplo, mvp-mesa-de-ayuda)." >&2
  exit 1
fi
if [[ "$nombre" == "mvp-starter" ]]; then
  echo "NOMBRE debe ser el del producto, no el del starter." >&2
  exit 1
fi
# Título visible (OpenAPI, pestaña, encabezado): el que se pase, o el nombre con espacios.
if [[ -z "$titulo" ]]; then
  titulo="$(echo "$nombre" | tr '-' ' ')"
fi

raiz="$(git rev-parse --show-toplevel)"
cd "$raiz"

# Archivos que usan el nombre del starter. Si agregas uno, agrégalo aquí.
archivos=(
  Makefile
  compose.yaml
  package.json package-lock.json
  api/wrangler.jsonc api/package.json api/package-lock.json api/pyproject.toml api/uv.lock
  api/src/plataforma/aplicacion.py
  tests/pyproject.toml tests/uv.lock
  web/package.json web/package-lock.json web/index.html web/src/App.tsx
  docs/openapi.json
)

if ! grep -q "mvp-starter" "${archivos[@]}"; then
  echo "No queda nada que renombrar: el proyecto ya tiene su nombre." >&2
  exit 1
fi

export NOMBRE="$nombre" TITULO="$titulo"
perl -pi -e 's/mvp-starter/$ENV{NOMBRE}/g; s/MVP Starter/$ENV{TITULO}/g' "${archivos[@]}"

echo "Listo: el proyecto se llama ${nombre} («${titulo}»)."
echo "Revisa los cambios con git diff y corre make up."
echo "Antes del primer deploy, crea la base D1 «${nombre}» y pon su id en api/wrangler.jsonc."
