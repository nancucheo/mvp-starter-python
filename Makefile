# Atajos (ADR-ST-008): los mismos para JP, para los agentes y para el CI. Todo corre en Docker.
COMPOSE ?= docker compose
WORKER = $(COMPOSE) run --rm --no-deps api
NODE = $(COMPOSE) run --rm --no-deps web

.PHONY: up down test lint format reset-db build deploy acceptance seguridad openapi contrato renombrar help

up: ## Levanta la base, la API y el front; la app queda en http://localhost:5173
	$(COMPOSE) up --build

down: ## Detiene los contenedores (la base local se conserva)
	$(COMPOSE) --profile e2e down

test: ## pytest dentro de api
	$(WORKER) uv run pytest

lint: ## ruff, mypy e import-linter en api; oxlint y tsc en web
	$(WORKER) sh -c "uv run ruff format --check . && uv run ruff check . && uv run mypy && PYTHONPATH=src uv run lint-imports"
	$(NODE) sh -c "npm ci --silent && npm run lint && npm run typecheck"

format: ## Aplica ruff format y las correcciones automáticas de ruff
	$(WORKER) sh -c "uv run ruff format . && uv run ruff check --fix ."

reset-db: ## Borra la base local y vuelve a migrar
	$(COMPOSE) rm -sf api migrate
	docker volume rm -f mvp-starter_d1-state
	$(COMPOSE) run --rm migrate

build: ## Build del front en web/dist
	$(COMPOSE) run --rm build-web

deploy: build ## Migraciones remotas y deploy; requiere CLOUDFLARE_API_TOKEN y CLOUDFLARE_ACCOUNT_ID
	$(COMPOSE) run --rm --no-deps -e CLOUDFLARE_API_TOKEN -e CLOUDFLARE_ACCOUNT_ID api sh -c \
		"uv run pywrangler d1 migrations apply mvp-starter --remote && uv run pywrangler deploy"

acceptance: ## Aceptación y E2E contra app, con base nueva. Filtro: make acceptance MARCAS=change-x
	$(COMPOSE) --profile e2e rm -sf app
	docker volume rm -f mvp-starter_d1-e2e
	$(COMPOSE) --profile e2e run --rm e2e uv run pytest $(if $(MARCAS),-m "$(MARCAS)")

seguridad: ## Schemathesis y ZAP contra app, desde docs/openapi.json (ADR-ST-011)
	@# app se levanta una sola vez y las pruebas corren con --no-deps: si no, cada run vuelve a correr
	@# build-web, reescribe web/dist y pywrangler dev se recarga en plena prueba (timeouts de Schemathesis).
	$(COMPOSE) --profile e2e ps --status running --services | grep -qx app || \
		$(COMPOSE) --profile e2e up -d --wait app
	$(COMPOSE) --profile e2e run --rm --no-deps e2e uv run schemathesis run /repo/docs/openapi.json \
		--url http://localhost:8787 --checks all
	@# ZAP corre con el usuario zap: la carpeta del reporte debe existir y aceptar escritura.
	mkdir -p tests/zap && chmod a+rwx tests/zap
	$(COMPOSE) --profile e2e run --rm --no-deps zap

openapi: ## Regenera docs/openapi.json desde FastAPI (ADR-ST-010)
	$(WORKER) sh -c "PYTHONPATH=src uv run python -m principal.contrato ../docs/openapi.json"

contrato: openapi ## Falla si docs/openapi.json no coincide con el código (ADR-ST-010)
	git diff --exit-code docs/openapi.json

renombrar: ## Cambia el nombre del starter por el del producto. Uso: make renombrar NOMBRE=mi-producto [TITULO="Mi producto"]
	@test -n "$(NOMBRE)" || (echo "Falta NOMBRE. Uso: make renombrar NOMBRE=mi-producto" && exit 1)
	bash scripts/renombrar.sh "$(NOMBRE)" "$(TITULO)"

help: ## Lista los atajos
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | sed 's/:.*## /\t/'
