# Imagen del Worker para desarrollo (ADR-ST-008): Node para wrangler y uv para pywrangler.
# workers-py exige uv >= 0.13.4 y < 0.13.10, y Python >= 3.11 para la CLI (spike de sd-test, ADR-ST-007).
FROM node:22-bookworm-slim
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /uvx /bin/
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*
ENV UV_LINK_MODE=copy \
    UV_PYTHON_INSTALL_DIR=/opt/python \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    WRANGLER_SEND_METRICS=false
WORKDIR /repo/api
COPY .python-version pyproject.toml uv.lock package.json package-lock.json ./
RUN uv python install && uv sync --frozen && npm ci
# pywrangler descarga el Python del Worker (según la compatibility_date) y Pyodide la primera vez que
# sincroniza. Se hace aquí para que queden en la imagen: .venv-workers vive en la carpeta montada y la
# comparten api y app, así que su intérprete tiene que existir en todos los contenedores.
COPY wrangler.jsonc pylock.toml ./
RUN uv run pywrangler sync && rm -rf .venv-workers python_modules
