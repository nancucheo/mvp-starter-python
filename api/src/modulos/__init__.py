"""Módulos del negocio, uno por capacidad (ADR-ST-012).

Cada módulo expone su API pública en su `__init__.py`: otro módulo solo importa desde ahí, nunca sus
archivos internos. Dentro de cada módulo las capas van rutas → servicio → dominio, y `dominio/` es
Python puro. import-linter verifica las tres reglas (`api/pyproject.toml`).
"""
