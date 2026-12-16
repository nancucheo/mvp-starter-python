"""Reglas del negocio del módulo de ejemplo.

Python puro (ADR-ST-007, ADR-ST-012): no importa FastAPI, Starlette, `js` ni lo que dependa de
ellos; import-linter lo impide y mypy lo revisa en modo estricto (ADR-ST-009). La hora llega por el
reloj inyectado de `plataforma.reloj` (ADR-ST-011).
"""
