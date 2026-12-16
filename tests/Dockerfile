# Pruebas de aceptación, E2E y seguridad (ADR-ST-011). Corre en la red del servicio app (ADR-ST-008).
FROM mcr.microsoft.com/playwright/python:v1.66.0-noble
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /uvx /bin/
ENV UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv
WORKDIR /repo/tests
COPY .python-version pyproject.toml uv.lock ./
RUN uv sync --frozen
