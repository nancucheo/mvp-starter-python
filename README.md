# mvp-starter-python

Plantilla para empezar un MVP con el arnés ya armado: backend en Python (FastAPI) y front en React +
TypeScript, en un solo Worker de Cloudflare con D1, desarrollo en Docker, CI con calidad y seguridad, y
reglas para agentes de IA. Las decisiones del starter están en [docs/DECISIONS.md](docs/DECISIONS.md)
(`ADR-ST-NNN`).

Viene de [`sd-test`](https://github.com/nancucheo/sd-test), donde se construyó y se probó: aquí queda solo
el arnés, sin producto (ADR-ST-017).

## Qué trae

| Pieza | Qué es | Decisión |
|---|---|---|
| `api/` | FastAPI en Python Workers, como monolito modular: `principal/` (composición), `plataforma/` (errores RFC 9457, logs, encabezados, reloj, salud, D1) y `modulos/ejemplo/` | ADR-ST-007, ADR-ST-010, ADR-ST-012, ADR-ST-013 |
| `web/` | SPA de React con Vite y TypeScript, servida por el mismo Worker; TanStack Query; `features/ejemplo/` | ADR-ST-012, ADR-ST-016 |
| `tests/` | Aceptación en Gherkin con Playwright, matriz de permisos, Schemathesis y ZAP | ADR-ST-011 |
| `compose.yaml` y `Makefile` | Todo corre en Docker, igual en local y en el CI | ADR-ST-008 |
| `.github/` | CI, seguridad, título del PR, deploy y Dependabot | ADR-ST-009 |
| `openspec/` | OpenSpec 2.4.1, con los hooks que escriben la aceptación antes del código | ADR-ST-004, ADR-ST-011 |
| `.rulesync/` | Reglas, permisos, hooks, MCP (Context7) y las skills `dev-backend-python`, `dev-frontend-react` y `open-pr` | ADR-ST-004, ADR-ST-017 |
| `docs/` | Índice de decisiones, plantillas de ADR, investigación (INV) y `AI-USAGE.md`, y el contrato `openapi.json` | ADR-ST-001, ADR-ST-003 |

Lo que **no** trae, porque lo decide cada producto: sesión, design system, módulos del negocio y sus
decisiones.

## Empezar un producto

1. **Crear el repo:** en GitHub, «Use this template» → nuevo repo (por ejemplo, `mvp-mi-producto`).
   Clónalo.
2. **Renombrar** (antes del primer `make up`):

   ```bash
   make renombrar NOMBRE=mvp-mi-producto TITULO="Mi producto"
   ```

3. **Levantar:**

   ```bash
   cp api/.dev.vars.example api/.dev.vars
   npm ci
   make up        # app en http://localhost:5173 y API en http://localhost:8787
   ```

4. **Instalar las skills de producto** de [`skills-tools`](https://github.com/nancucheo/skills-tools):
   agrega su `sources` en `rulesync.jsonc` (hay un ejemplo comentado), y corre
   `npm run skills:install` y `npm run skills:generate`. Commitea `rulesync.lock`; `.rulesync/**/.curated/`
   no se sube.
5. **Reglas del producto:** crea `.rulesync/rules/20-producto.md` (con `root: true`) con qué producto es,
   sus fuentes y sus convenciones. rulesync lo combina con `10-starter.md` en `CLAUDE.md` y `AGENTS.md`.
   No edites `10-starter.md`.
6. **Decisiones del producto:** van como `ADR-NNN` en `docs/decisions/`, con
   [la plantilla](docs/decisions/adr-template.md), y se agregan a la parte de producto de
   `docs/DECISIONS.md`.
7. **Primer módulo real:** la primera ola que cree uno borra `api/src/modulos/ejemplo/` y
   `web/src/features/ejemplo/`.

### Lo que configura una persona (no un agente)

- [ ] GitHub: ruleset para `main` (PR obligatorio, sin force push ni borrado; checks requeridos: «Reglas y
      specs», «App», «Título del PR», zizmor, pip-audit, «Revisión de dependencias»), «Rebase and merge»
      como único método de merge, CodeQL con la configuración por defecto, secret scanning y push
      protection.
- [ ] Cloudflare: crear la base D1 con el nombre del proyecto y poner su id en `api/wrangler.jsonc`; un
      token con permisos de Workers y D1.
- [ ] GitHub: environment `production` con los secretos `CLOUDFLARE_API_TOKEN` y `CLOUDFLARE_ACCOUNT_ID`,
      y la variable del repo `DEPLOY_HABILITADO=true` cuando se quiera desplegar.
- [ ] Los secretos del Worker que defina el producto: `pywrangler secret put <NOMBRE>`.

## Comandos

| Comando | Qué hace |
|---|---|
| `make up` / `make down` | Levanta o detiene la base, la API y el front |
| `make test` | pytest dentro del contenedor `api` |
| `make lint` | ruff, mypy e import-linter en `api/`; oxlint y `tsc` en `web/` |
| `make format` | `ruff format` y las correcciones automáticas de ruff |
| `make reset-db` | Borra la base local y vuelve a migrar |
| `make build` | Build del front en `web/dist` |
| `make acceptance` | Aceptación y E2E contra `app`, con reloj fijo y base nueva. Un change: `make acceptance MARCAS=change-<nombre>` |
| `make seguridad` | Schemathesis y ZAP contra `app`, desde `docs/openapi.json` |
| `make openapi` / `make contrato` | Regenera `docs/openapi.json` / falla si no coincide con el código |
| `make renombrar NOMBRE=…` | Cambia el nombre del starter por el del producto |
| `make deploy` | Migraciones remotas y deploy; requiere `CLOUDFLARE_API_TOKEN` y `CLOUDFLARE_ACCOUNT_ID` |
| `npm run skills:install` / `skills:generate` / `skills:check` | Instala las skills de otros repos, genera las de cada agente y verifica que coincidan |
| `npm run specs:validate` | Valida en modo estricto los changes y specs de OpenSpec |

Requisitos: Docker y Node.js 22.22 o superior. Usa siempre `npx openspec` y `npx rulesync` para correr las
versiones fijadas del proyecto. La primera vez, `make up` tarda varios minutos y la primera request a la
API, entre 10 y 20 s, mientras Python carga en `workerd`. Si un puerto está ocupado:
`API_PORT=8788 WEB_PORT=5174 make up`.

## Cómo se trabaja con agentes

Las reglas, las skills, el MCP (Context7), los permisos y los hooks se escriben una vez en `.rulesync/` y
rulesync los genera para Claude Code, Codex y Antigravity CLI. No edites los archivos generados
(`CLAUDE.md`, `AGENTS.md`, `.claude/`, `.agents/`, `.codex/`, `.mcp.json`).

Con las skills de `skills-tools`, el producto se define en tres pasos antes del código:
`mvp-lean-inception` (MVP) → `mvp-prototype` (prototipo) → `mvp-to-specs` (un change de OpenSpec por
ola). Después, cada change sigue propose → apply → verify → archive, y los PR se abren con `open-pr`.
