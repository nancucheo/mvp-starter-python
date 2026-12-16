# DECISIONS

Índice de las decisiones del proyecto. Cada decisión vive en su propio archivo, en formato MADR
(ADR-ST-001). Aquí quedan el índice, los supuestos, los pendientes y las investigaciones.

**Cómo leer las decisiones (personas y agentes):**

- **Aceptada:** obligatoria. Sus «Reglas para agentes» se cumplen siempre. Si una tarea choca con una
  decisión aceptada, se detiene el trabajo y se discute si cambia la tarea o se propone una decisión que la
  reemplace.
- **Propuesta:** contexto, no obligatoria.
- **Reemplazada por …:** historia; no gobierna el trabajo actual.
- **Descartada:** se evaluó y no se adoptó.

Hay dos tipos de decisiones:

| Prefijo | Qué decide | Dónde |
|---|---|---|
| `ADR-NNN` | El producto | [`decisions/`](decisions/) |
| `ADR-ST-NNN` | El starter del que parte el proyecto (`mvp-starter-python`): proceso, herramientas, stack y arnés | [`decisions/starter/`](decisions/starter/) |

<!-- PRODUCTO: al crear un producto desde el starter, esta parte se completa con sus decisiones. Incluye
«Cómo se tomaron estas decisiones», las secciones que pida el proyecto (por ejemplo, un enunciado),
los supuestos S-NN, las investigaciones INV-NNN y los pendientes. -->

## Decisiones del producto

Este proyecto todavía no registra decisiones de producto.

| ID | Decisión | Estado | Origen |
|---|---|---|---|

## Decisiones del starter

Vienen de [`mvp-starter-python`](https://github.com/nancucheo/mvp-starter-python). Un producto no las
modifica: si una decisión del producto choca con una, se detiene y se discute (ADR-ST-001).

| ID | Decisión | Estado | Área |
|---|---|---|---|
| [ADR-ST-001](decisions/starter/0001-decisiones-en-archivos-madr-y-dos-niveles.md) | Cada decisión vive en su archivo con formato MADR; `DECISIONS.md` es el índice; las del starter y las del producto se distinguen por prefijo | Aceptada | Proceso |
| [ADR-ST-002](decisions/starter/0002-commits-conventional-con-assisted-by.md) | Los commits siguen Conventional Commits 1.0.0 con footers `Refs` y `Assisted-by` | Aceptada | Proceso |
| [ADR-ST-003](decisions/starter/0003-ai-usage-con-registro-en-vivo.md) | `AI-USAGE.md` responde las preguntas sobre el uso de IA y lleva un registro en vivo | Aceptada | Proceso |
| [ADR-ST-004](decisions/starter/0004-rulesync-y-openspec.md) | Las reglas para agentes se gestionan con rulesync y el desarrollo con OpenSpec | Aceptada | Herramientas |
| [ADR-ST-005](decisions/starter/0005-pr-abierto-por-el-agente-con-plantilla.md) | Los PR los abre el agente con la plantilla del repo y un título en Conventional Commits; el merge es de JP | Aceptada | Proceso |
| [ADR-ST-006](decisions/starter/0006-override-de-skills-por-vulnerabilidad-de-tar.md) | Se fuerza `skills` 1.11.0 con un override de npm hasta que OpenSpec corrija su dependencia vulnerable de `tar` | Aceptada | Proceso |
| [ADR-ST-007](decisions/starter/0007-stack-python-react-en-un-worker-de-cloudflare.md) | El stack es FastAPI (Python) y React (Vite) en un solo Worker de Cloudflare, con D1 | Aceptada | Arquitectura |
| [ADR-ST-008](decisions/starter/0008-desarrollo-local-en-docker-compose.md) | Todo el desarrollo local corre en Docker Compose y emula el Worker y D1 con `pywrangler dev` | Aceptada | Proceso |
| [ADR-ST-009](decisions/starter/0009-herramientas-de-calidad-seguridad-y-despliegue.md) | Las herramientas de calidad, seguridad y despliegue vienen preparadas, y lo que obliga vive en el CI | Aceptada | Proceso |
| [ADR-ST-010](decisions/starter/0010-contrato-openapi-errores-rfc9457-y-excepciones-otel.md) | El contrato de la API es OpenAPI 3.1; los errores siguen RFC 9457 y las excepciones se registran con OpenTelemetry | Aceptada | Arquitectura |
| [ADR-ST-011](decisions/starter/0011-estrategia-de-pruebas.md) | El arnés de pruebas: aceptación en Gherkin antes del código, reloj inyectado, matriz de permisos y seguridad desde el contrato, todo en el CI | Aceptada | Proceso |
| [ADR-ST-012](decisions/starter/0012-monolito-modular-con-limites-verificados.md) | El código es un monolito modular, un módulo por capacidad del negocio, con límites que verifican import-linter y oxlint | Aceptada | Arquitectura |
| [ADR-ST-013](decisions/starter/0013-asincronia-y-acceso-a-datos-con-repositorio.md) | El código es asíncrono de punta a punta y cada módulo accede a D1 con un repositorio que implementa un puerto del dominio | Aceptada | Arquitectura |
| [ADR-ST-014](decisions/starter/0014-fechas-en-iso-8601-utc.md) | Las fechas de la API van en ISO 8601 (perfil RFC 3339), en UTC con «Z» | Aceptada | Arquitectura |
| [ADR-ST-015](decisions/starter/0015-healthchecks-livez-y-readyz.md) | La API expone `/api/livez` y `/api/readyz` en formato `application/health+json`, y el front se verifica con un smoke E2E | Aceptada | Arquitectura |
| [ADR-ST-016](decisions/starter/0016-tanstack-query-para-los-datos-del-front.md) | El front maneja los datos de la API con TanStack Query | Aceptada | Arquitectura |
| [ADR-ST-017](decisions/starter/0017-starter-skills-tools-y-producto.md) | El trabajo se reparte en tres repos: este starter, `skills-tools` y el producto; las reglas se combinan en capas y las skills de producto se instalan fijadas a un tag | Aceptada | Proceso |
