---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-007 · El stack es FastAPI (Python) y React (Vite) en un solo Worker de Cloudflare, con D1

Área: Arquitectura · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-018 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0018-stack-python-react-en-un-worker.md) · Relacionadas: ADR-ST-008, ADR-ST-012, ADR-ST-013, ADR-ST-017

## Contexto y problema

Un MVP debe poder probarse en vivo desde el primer día, sin costo y con un stack que JP conoce y puede
defender línea por línea. La investigación y el spike de `sd-test` (INV-005, 2026-12-15) midieron
Cloudflare Workers con Python y D1.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Worker en TypeScript (por ejemplo, Hono) | Es el lenguaje nativo de Workers. Se elige Python porque es el que JP tiene más a mano, y así pruebas, tipos y seguridad quedan en un solo lenguaje y un solo runner (pytest) |
| Next.js en Workers | Un MVP de pantallas internas no necesita renderizado en servidor ni SEO; sumaría otro runtime y otro deploy |
| Dos Workers (front y API) | Dos deploys y CORS entre dominios, sin beneficio |
| Postgres administrado fuera de Cloudflare | Otro proveedor y otra cuenta; D1 cubre un MVP y crece con el plan pagado |
| Solo local, sin despliegue | No se puede probar en vivo |
| Otro proveedor de nube | **Decisión de JP:** Cloudflare es la forma más rápida que tiene de proveer algo productivo con casi nada de inversión. Otros proveedores no se evaluaron |

## Resultado de la decisión

| Capa | Elección |
|---|---|
| Backend | Python con FastAPI, en Python Workers; se despliega con `pywrangler deploy` |
| Frontend | React con Vite y TypeScript: una SPA servida como static assets del mismo Worker |
| Ruteo | `run_worker_first: ["/api", "/api/*"]`: solo la API ejecuta Python; el resto lo sirve el SPA |
| Datos | D1, con migraciones SQL versionadas en `api/migrations/` |
| Desarrollo local | ADR-ST-008 |

```
Navegador ──► Worker ──┬─ static assets (build de React)
                       └─ /api/* → FastAPI ──► D1
```

### Consecuencias

- ✅ Un deploy, un dominio y sin CORS.
- ✅ Costo cero para empezar; las páginas del front no consumen requests del Worker.
- ✅ El mismo stack crece con el plan pagado (Workers Paid, desde USD 5/mes).
- ⚠️ El plan gratis limita la CPU a 10 ms por request. En el spike, las lecturas usaron ~6 ms y las
  escrituras entre 7 y 21 ms; si los excesos se repiten, Cloudflare corta con el error 1102. El plan
  gratis sirve para probar; producción con escrituras frecuentes necesita el plan pagado.
- ⚠️ D1 no tiene transacciones interactivas: lo que debe ir junto va en un `batch()` atómico
  (ADR-ST-013).
- ⚠️ Python Workers corre sobre Pyodide: solo sirven paquetes de Python puro o incluidos en Pyodide.
- ⚠️ D1 queda en la región ENAM; no hay ubicación en Sudamérica.

### Lo que se aprendió en el spike (2026-12-15, `sd-test`)

- `/api` sin barra final caía en el SPA: por eso `run_worker_first` incluye `"/api"`. El OpenAPI va en
  `/api/openapi.json`, porque `/openapi.json` lo atiende el SPA.
- `run_worker_first` con lista de rutas necesita wrangler ≥ 4.20 (la plantilla oficial trae wrangler 3).
- `workers-py` 1.17.10 exige Python ≥ 3.11 para la CLI; la versión de Python del Worker la decide la
  `compatibility_date` (`2026-12-01` → Python 3.14 sobre Pyodide).
- Un bundle con FastAPI y Pydantic pesa ~10 MB sin comprimir (límite 64 MiB).
- `AUTOINCREMENT` escribe dos filas por INSERT (también `sqlite_sequence`).

### Reglas para agentes (confirmación)

- No uses `AUTOINCREMENT` en D1: `INTEGER PRIMARY KEY` basta.
- Mantén `"/api"` y `"/api/*"` en `run_worker_first`, y toda ruta de la API bajo `/api/`.
- No agregues un segundo Worker ni otro proveedor de nube sin una decisión nueva.
- Backend en Python con FastAPI y frontend en React con Vite; sin Next.js ni otro framework de servidor.
- Toda dependencia nueva de Python debe ser de Python puro o estar en Pyodide; si no, detente y avisa.
- Los cambios de esquema van como migraciones SQL numeradas; nunca se modifica la base a mano.
