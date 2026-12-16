---
root: true
targets: ["*"]
description: "Reglas del starter (mvp-starter-python) para cualquier agente"
globs: ["**/*"]
---

# Reglas del starter

Proyecto creado desde `mvp-starter-python`: Python (FastAPI) y React + TypeScript en un Worker de
Cloudflare, con D1. Estas reglas valen para cualquier producto creado desde el starter. Las del producto
van en `.rulesync/rules/20-producto.md`, que rulesync combina con estas en `CLAUDE.md` y `AGENTS.md`
(ADR-ST-017). Este archivo se genera con rulesync: no lo edites a mano, y no edites `10-starter.md` desde
un producto.

## Idioma

- Escribe en español: documentos, mensajes de commit, comentarios y textos de la interfaz.
- Los identificadores del código y las palabras clave estructurales (OpenSpec `SHALL`/`MUST`, Gherkin
  `Given`/`When`/`Then`) van en inglés.

## Fuentes de verdad (léelas antes de proponer o escribir)

| Qué | Dónde |
|---|---|
| Decisiones | Índice en `docs/DECISIONS.md`. Del producto: `ADR-NNN` en `docs/decisions/`. Del starter: `ADR-ST-NNN` en `docs/decisions/starter/` (ADR-ST-001) |
| Alcance del producto | La última versión cerrada de `docs/mvps/MVP<NN>-…/MVP<NN>-…-v<N>.md` y su `prototipo-v<N>/README.md` |
| Comportamiento vigente | `openspec/specs/` |
| Investigaciones | `docs/research/INV-NNN-*.md` (hallazgos, no decisiones; plantilla en `docs/research/plantilla-inv.md`) |
| Estilo de la interfaz | `docs/DESIGN-SYSTEM.md`, si el producto lo define |

- Una decisión **Aceptada** es obligatoria: cumple sus «Reglas para agentes». Una **Propuesta** es
  contexto.
- Si una tarea choca con una decisión aceptada, detente y propone una decisión que la reemplace. Nunca la
  rompas en silencio. Los `ADR-ST-NNN` no se modifican desde un producto: si uno choca, avisa.

## Cómo se trabaja

- Todo cambio de producto pasa por un change de OpenSpec: propose → apply → verify → archive (ADR-ST-004).
- Las decisiones nuevas se escriben con `docs/decisions/adr-template.md` y se agregan al índice en el
  mismo commit (ADR-ST-001). Si el producto tiene una skill para registrarlas, úsala.
- Commits en Conventional Commits, con los footers `Refs: ADR-NNN` o `Refs: ADR-ST-NNN` y
  `Assisted-by: <herramienta>:<modelo>` (ADR-ST-002). En `Refs` van las decisiones que el cambio aplica o
  modifica, no todas las del área; si todavía no existe, escribe `[Pendiente]`.
- Trabaja en una rama y abre el PR con la skill `open-pr` (ADR-ST-005). Nunca hagas push a `main`, force push
  ni merge de PRs: el merge lo hace JP.
- No edites `.github/workflows/**`: si un cambio lo necesita, detente y avisa.
- No edites los archivos generados por rulesync (`CLAUDE.md`, `AGENTS.md`, `.claude/`, `.agents/`,
  `.codex/`, `.mcp.json`). Cambia la fuente en `.rulesync/` y corre `npm run skills:generate`.
- Antes de usar una API de una librería o plataforma (FastAPI, Pydantic, Workers, React, Vite, TanStack
  Query, Playwright, OpenSpec), consulta Context7: `resolve-library-id` y después `query-docs` con el
  parámetro `version` igual a la versión de `api/uv.lock` o `web/package-lock.json`. No inventes
  funciones ni opciones.
- Si Context7 no tiene esa versión (pasa con FastAPI y TanStack Query), dilo y verifica, en este orden:
  la skill oficial que trae el paquete (FastAPI: `fastapi/.agents/skills/fastapi/`) o los tipos
  instalados (`web/node_modules/<paquete>/**/*.d.ts`); el código instalado; y al final la documentación
  vigente, avisando que no es la de esa versión. Di siempre qué fuente usaste.
- Antes de escribir código, carga la skill `dev-backend-python` (para `api/`) o `dev-frontend-react` (para `web/`).
- Las skills de terceros se usan fijadas a una versión o commit y leídas antes; nunca la rama principal sin
  revisar. Las de `skills-tools` se instalan con `npx rulesync install` (fijadas a un tag en
  `rulesync.jsonc`); no subas `.rulesync/**/.curated/` (ADR-ST-017).
- No escribas en las skills `dev-*` nada específico de un producto: va en sus decisiones y en
  `20-producto.md` (ADR-ST-017).

## Seguridad

- Nunca escribas secretos, tokens ni claves en el repo. Los secretos locales van en `.dev.vars`, que no se
  versiona.
- No leas `.env*` ni `.dev.vars`: tienen secretos. Si una tarea los necesita, pídele a JP el dato puntual.
- No leas archivos fuera de este repositorio.
- No corras `npm audit fix --force` (ADR-ST-006).

## Honestidad

- No inventes datos, métricas ni resultados. Lo que no se sabe se marca como `[Pendiente]`.
- Si no pudiste verificar algo, dilo.

## Comandos

| Comando | Qué hace |
|---|---|
| `npm run skills:generate` | Genera reglas, skills, MCP y permisos de cada agente desde `.rulesync/` |
| `npm run skills:check` | Falla si lo generado no coincide con su fuente |
| `npm run specs:validate` | Valida en modo estricto los changes y specs de OpenSpec |
| `make up` / `make down` | Levanta o detiene la app en Docker (ADR-ST-008); no corras Python ni Node del proyecto fuera de Docker |
| `make test` | pytest dentro del contenedor `api` |
| `make lint` | ruff, mypy e import-linter en `api/`; oxlint y `tsc` en `web/` |
| `make format` | Aplica `ruff format` y `ruff check --fix` |
| `make acceptance` | Aceptación y E2E; un change: `make acceptance MARCAS=change-<nombre>` |
| `make seguridad` | Schemathesis y ZAP desde `docs/openapi.json` |
| `make openapi` | Regenera `docs/openapi.json`; córrelo y commitéalo cuando cambie una ruta o un modelo |
| `make renombrar NOMBRE=<nombre>` | Cambia el nombre del starter por el del producto (una vez, al crearlo) |

## Estructura del código (ADR-ST-012)

- Monolito modular: cada capacidad vive en `api/src/modulos/<modulo>/` y `web/src/features/<modulo>/`.
  Otro módulo se importa solo por su API pública (`__init__.py` o `index.ts`).
- Dentro de un módulo, las capas van `rutas` → `servicio` → `dominio`. El dominio es Python puro: no
  importa FastAPI, Starlette, `js` ni `workers` (ADR-ST-007).
- Lo transversal vive en `api/src/plataforma/`: errores RFC 9457 (ADR-ST-010), logs, encabezados y el reloj.
  `plataforma` no importa `modulos`; los routers se registran en `api/src/principal/`.
- La hora actual se obtiene del reloj inyectado (`plataforma/reloj.py`, `Depends(obtener_reloj)`), nunca
  de `datetime.now()` (ADR-ST-011).
- Todo I/O es asíncrono (`async def`, `asyncio.gather`); no hay hilos en Python Workers. Cada módulo
  accede a D1 con un repositorio que implementa un puerto del dominio (ADR-ST-013).
- Fechas de la API en ISO 8601, UTC con `Z` (ADR-ST-014). Healthchecks: `/api/livez` y `/api/readyz`
  (ADR-ST-015). Datos del front con TanStack Query (ADR-ST-016).
- import-linter (`make lint`) y oxlint verifican estos límites; no agregues excepciones para que pasen.
