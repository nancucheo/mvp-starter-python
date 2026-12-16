---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-015 · La API expone `/api/livez` y `/api/readyz` en formato `application/health+json`, y el front se verifica con un smoke E2E

Área: Arquitectura · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-029 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0029-healthchecks-livez-y-readyz.md) · Relacionadas: ADR-ST-008, ADR-ST-010, ADR-ST-011, ADR-ST-014

## Contexto y problema

En Workers no hay un orquestador que reinicie el proceso: los consumidores de la salud son Docker
Compose, el CI y un monitor externo. Para la API existen la convención liveness/readiness de
[Kubernetes](https://kubernetes.io/docs/reference/using-api/health-checks/) y un
[borrador IETF](https://datatracker.ietf.org/doc/html/draft-inadarei-api-health-check) para el formato;
para un front estático no hay estándar.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Un solo endpoint que revisa D1 | Cada consulta gasta una lectura y no distingue «la API no responde» de «D1 no responde» |
| Nombres en español | Los monitores reconocen `livez` y `readyz` |
| JSON propio | El borrador IETF ya define `status`, `checks` y el tipo de medio |
| Healthcheck propio del front | El smoke E2E prueba lo que ve el usuario: la app carga y llega a la API |

## Resultado de la decisión

| Endpoint | Pregunta | Qué revisa | Respuesta |
|---|---|---|---|
| `GET /api/livez` | ¿El Worker responde? | Nada externo; informa la hora del reloj | 200 `pass` |
| `GET /api/readyz` | ¿Puede atender? | `SELECT 1` en D1 | 200 `pass` o 503 `fail` |

- `application/health+json` con `status`, `version` y `checks`; `Cache-Control: no-store`.
- No exigen sesión, aunque el producto la agregue. No exponen la causa de una falla: queda en el log.
- Docker Compose espera `/api/readyz` antes de correr las pruebas.
- **Front:** `tests/aceptacion/esqueleto.feature` abre la app, comprueba que llega a la API y que
  `/api/readyz` responde `pass`. Corre en cada PR.

### Consecuencias

- ✅ Un monitor puede vigilar `livez` sin costo de D1.
- ⚠️ `readyz` gasta una lectura de D1 por consulta.
- ⚠️ El borrador IETF no es un RFC.

### Reglas para agentes (confirmación)

- No exijas sesión en `/api/livez` ni en `/api/readyz`, ni les agregues datos de negocio.
- No pongas detalles de una falla en la respuesta de salud: regístralos con `registrar()`.
- Si un módulo agrega una dependencia externa crítica, agrega su chequeo a `readyz`, no a `livez`.
