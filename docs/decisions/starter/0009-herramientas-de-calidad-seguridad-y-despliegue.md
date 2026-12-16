---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-009 · Las herramientas de calidad, seguridad y despliegue vienen preparadas, y lo que obliga vive en el CI

Área: Proceso · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-021 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0021-herramientas-de-calidad-seguridad-y-despliegue.md) · Relacionadas: ADR-ST-002, ADR-ST-004, ADR-ST-005, ADR-ST-010, ADR-ST-011, ADR-ST-012

## Contexto y problema

Las herramientas de calidad, seguridad y despliegue deben funcionar igual con cualquier agente o
developer. JP ya trabaja con testing automatizado, revisión técnica, observabilidad y desarrollo agéntico
en el que revisa lo que generan los agentes; esta decisión elige las herramientas concretas para este
stack.

**Principio:** lo que depende de la herramienta de cada developer (hooks, skills, comandos del agente) es
**ayuda**; lo que **obliga** vive en el CI y en la protección de `main`, que no saben qué agente se usó.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Skill propia que revise el diff contra las reglas | La cubren `/opsx:verify` y la matriz de permisos, que prueba el comportamiento |
| Revisión de seguridad con IA en cada PR (Action) | Consume una API key, no está protegida contra prompt injection; CodeQL, Schemathesis, ZAP y la matriz cubren lo mismo de forma determinística |
| Terraform | Son una base D1 y un Worker; `pywrangler` alcanza |
| Sentry | Las excepciones quedan en Workers Logs con atributos de OpenTelemetry (ADR-ST-010) |
| OpenSSF Scorecard | Informativo; no aporta a un MVP |
| Escaneo de imágenes de contenedores | No se despliegan contenedores: Docker es solo para desarrollo |

## Resultado de la decisión

**1. Proceso y agentes (ayuda):** OpenSpec con hooks de ciclo de vida (ADR-ST-011), rulesync
(ADR-ST-004), Context7 como MCP para la documentación de cada versión, `/security-review` de Claude Code
antes de abrir el PR.

**2. Permisos y hooks del agente (ayuda, generados por rulesync):**

- Bloqueos nativos de cada agente (`.rulesync/permissions.jsonc`): editar `.github/workflows/**`, `.env*`
  y `.dev.vars`; leer `.env*`, `.dev.vars` y, en Claude Code, lo que esté fuera del repo; `rm -rf`,
  `git push --force`, push a `main` y `gh pr merge`.
- Codex no admite bloquear la lectura fuera del repo; Antigravity CLI solo tiene permisos globales.
- Hook `PostToolUse` (`scripts/agentes/post-edicion.sh`): si se editó Python en `api/` y el contenedor
  está arriba, corre ruff, mypy e import-linter y le devuelve los errores al agente.

**3. Calidad de código (obliga, en el CI):**

| Herramienta | Configuración |
|---|---|
| ruff | `E`, `F`, `S` y el catálogo de Clean Code: `PLR0913` (máx. 3 argumentos), `C901`, `PLR2004`, `ERA001`, `N`, `ARG`, `B`, `SIM` |
| import-linter | Capas, independencia entre módulos y dominio puro (ADR-ST-012) |
| mypy | `--strict` sobre `api/src/`, salvo `entry.py` |
| oxlint | La configuración de la plantilla de Vite más `react/no-danger` y los límites entre features |
| TypeScript | `tsc --noEmit` |

**4. CI (obliga):**

| Workflow | Qué corre |
|---|---|
| `ci.yml` | `npm audit`, `rulesync install --frozen` y `skills:check` (ADR-ST-017), `specs:validate`, `uv lock --check`, `make lint`, `make test`, `make contrato`, `make acceptance` y `make seguridad`, con el mismo Compose del desarrollo local |
| `security.yml` | pip-audit, `dependency-review` en cada PR y zizmor sobre los workflows |
| `pr.yml` | Título del PR en Conventional Commits (ADR-ST-005) |
| CodeQL | Configuración por defecto de GitHub (Python y TypeScript) |

Todos los workflows declaran `permissions: contents: read` y suben permisos solo en el job que los
necesita. Cada `uses:` va fijado a un SHA completo, con la versión en un comentario.

**5. Cadena de suministro:** Dependabot para `uv`, `npm`, `github-actions` y `docker`, con cooldown de 7
días; versiones exactas en `uv.lock` y `package-lock.json`.

**6. Despliegue:** `deploy.yml`, reutilizable, que `ci.yml` llama solo en `main`, después de que pase
todo y si la variable `DEPLOY_HABILITADO` vale `true`. Aplica las migraciones remotas y corre
`pywrangler deploy` con el token del environment `production`.

**7. Observabilidad:** Workers Logs de Cloudflare (`observability` en `wrangler.jsonc`): 0,5 GB de
ingesta al día y 7 días de retención en el plan gratis.

### Consecuencias

- ✅ Cualquier developer, con cualquier herramienta, pasa por los mismos controles.
- ✅ Las reglas de Clean Code y de imports se revisan sin costo de tokens.
- ⚠️ Los hooks solo protegen a los agentes configurados en rulesync; por eso lo que obliga está en el CI.
- ⚠️ La protección de `main` (ruleset, CodeQL, secret scanning) se configura a mano en cada repo: está en
  la checklist del README.

### Reglas para agentes (confirmación)

- No desactives reglas de ruff, mypy ni oxlint para que un check pase; propón el cambio de configuración en
  un PR aparte, con la razón.
- No edites `.github/workflows/**`; si un cambio lo necesita, detente y avisa.
- Toda Action nueva va fijada a un SHA completo, con la versión en un comentario.
- Toda dependencia nueva se agrega con versión exacta en el lock; nunca con `@latest`.
- Corre `make lint` y `make test` antes de dar una tarea por terminada.
- No despliegues desde tu máquina: el único camino a producción es `deploy.yml`.
