---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-012 · El código es un monolito modular, un módulo por capacidad del negocio, con límites que verifican import-linter y oxlint

Área: Arquitectura · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-026 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0026-monolito-modular-con-limites-verificados.md) · Relacionadas: ADR-ST-007, ADR-ST-009, ADR-ST-013

## Contexto y problema

Con varias capacidades en una sola carpeta de dominio, el código se acopla sin que nada lo detecte, y más
cuando lo escriben agentes. En `sd-test` el esqueleto nació con capas técnicas globales y hubo que
reestructurarlo cuatro horas después: el starter nace modular.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Capas técnicas globales (`app/` y `domain/`) | Mezcla las capacidades; nada impide usar los internos de otra |
| Un Worker por módulo | Contradice ADR-ST-007: más deploys y llamadas entre servicios |
| Monolito modular solo por convención | Una regla que vive solo en el README se rompe en silencio |
| Un paquete de Python por módulo (workspace de uv) | Un `pyproject.toml` por módulo y más configuración del bundle |
| ruff `TID251` | No ve imports indirectos, capas ni independencia entre módulos |
| ESLint con `import/no-restricted-paths` | La plantilla de Vite trae oxlint; sumar ESLint duplica el linter |

## Resultado de la decisión

```
api/src/
  entry.py         # Worker: pasa cada request a principal.crear_app()
  principal/       # raíz de composición: une plataforma y módulos; contrato.py exporta el OpenAPI
  plataforma/      # transversal: aplicación, errores, registro, seguridad, reloj, salud, D1, dependencias
  modulos/<modulo>/  # __init__.py = API pública; dominio/, repositorio.py, servicio.py, rutas.py
web/src/
  plataforma/      # cliente de consultas, salud
  features/<modulo>/ # index.ts = API pública
```

El starter trae un módulo `ejemplo` (vacío, en `api/` y en `web/`). La primera ola de un producto que cree
un módulo real lo borra.

**Contratos de import-linter** (`api/pyproject.toml`, en `make lint` y en el CI):

| Contrato | Regla |
|---|---|
| Capas de la app | `principal` → `modulos` → `plataforma`: la plataforma no conoce los módulos |
| API pública | Un módulo importa de otro solo su paquete (`__init__.py`), nunca sus archivos internos |
| Capas de cada módulo | `rutas` → `servicio` \| `repositorio` → `dominio`; servicio y repositorio no se importan entre sí |
| Dominio puro | `modulos.*.dominio` no importa `fastapi`, `starlette`, `js` ni `workers` |

**Front:** oxlint `no-restricted-imports` impide importar una feature por algo distinto de su `index.ts`.
Con más de una feature, cada una suma un `override` en `web/.oxlintrc.json` que le prohíbe las carpetas
internas de las otras (las rutas relativas entre features no pasan por `features/`).

### Consecuencias

- ✅ Los límites se rompen solo con un cambio visible en la configuración.
- ✅ Agregar una capacidad es agregar una carpeta con su API pública.
- ⚠️ Más carpetas y archivos que una estructura plana.

### Reglas para agentes (confirmación)

- Cada capacidad vive en `api/src/modulos/<modulo>/` y `web/src/features/<modulo>/`; otro módulo se
  importa solo por su API pública.
- El dominio es Python puro.
- `plataforma` no importa `modulos`; los routers se registran en `principal/`.
- No agregues excepciones a import-linter ni a oxlint para que pasen; si un límite no sirve, propón una
  decisión nueva.
- Al crear una feature del front, agrega su `override` en `web/.oxlintrc.json`.
