---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-011 · El arnés de pruebas: aceptación en Gherkin antes del código, reloj inyectado, matriz de permisos y seguridad desde el contrato, todo en el CI

Área: Proceso · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-023 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0023-estrategia-de-pruebas.md) · Relacionadas: ADR-ST-008, ADR-ST-009, ADR-ST-010

## Contexto y problema

Un MVP tiene que decir qué se probó, qué no y dónde se puso el esfuerzo. Las pruebas de aceptación deben
correr solas, no depender de que alguien las recorra a mano, y no fallar según la hora a la que corran.
Se basa en [ISTQB CTFL v4.0.1](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf)
y en [OWASP API Security Top 10 2023, API1](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/).

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Casos de aceptación en un documento que se recorre a mano | Nadie garantiza que se ejecuten |
| Buscar cobertura total | El esfuerzo va donde está el riesgo, que decide cada producto |
| E2E con Playwright en TypeScript | Un segundo runner y lenguaje; con pytest-bdd todo corre con pytest |
| Un test a mano por cada regla de permisos | Una matriz de datos lo reduce a una línea por caso |
| Usar la hora real en las pruebas | Los escenarios que dependen del tiempo fallarían según la hora |

## Resultado de la decisión

| Nivel | Herramienta | Dónde |
|---|---|---|
| Unitarias e integración | pytest (+ pytest-cov) | `api/tests/` |
| Seguridad por reglas de negocio | Matriz `tests/seguridad/matriz-permisos.yaml` y un test que la recorre | El producto define el inicio de sesión (fixture `iniciar_sesion` en `tests/seguridad/conftest.py`) y suma una fila por regla |
| Seguridad genérica | Schemathesis (`--checks all`) y ZAP en modo API, desde `docs/openapi.json` | `make seguridad` |
| Contrato | Diferencia de `docs/openapi.json` | `make contrato` |
| Aceptación y E2E | pytest-bdd + Playwright para Python, contra `app` | `tests/aceptacion/<capacidad>.feature`; `esqueleto.feature` es la prueba de humo |

- **Aceptación antes del código:** hooks de OpenSpec (`openspec/config.yaml`). `change.apply.before`
  (auto) escribe los escenarios del change; `change.apply.completed` (sugerido) ofrece correrlos.
- Cada escenario lleva `@CP-NN`, `@F-NN`, `@O-NN` y `@change-<nombre>`. Si un change modifica un
  requisito, modifica su escenario.
- **Reloj inyectado:** `plataforma/reloj.py`; en el perfil `e2e`, `app` arranca con `RELOJ_FIJO`.
- **Cobertura:** un único umbral, solo en `api/pyproject.toml`; lo fija el primer change.
- **Qué probar primero** (dónde está el riesgo) lo decide cada producto en su estrategia de calidad.

### Consecuencias

- ✅ Las pruebas de aceptación no dependen de que alguien las recorra a mano.
- ✅ Agregar un caso de permisos es agregar una línea.
- ⚠️ El dominio nunca lee la hora del sistema.
- ⚠️ Gherkin suma los step definitions que hay que mantener.
- ⚠️ No se emulan la carga ni el límite de CPU; se miden al desplegar.

### Reglas para agentes (confirmación)

- Todo `Scenario` de un delta spec tiene un escenario en `tests/aceptacion/` con su `@CP-NN`.
- Toda regla de permisos nueva o modificada agrega o cambia su fila en `matriz-permisos.yaml`.
- En el dominio nunca leas la hora del sistema (`datetime.now()`, `time.time()`): usa el reloj inyectado.
- Las pruebas de aceptación y E2E corren contra `app`, no contra `web`.
- No bajes ni dupliques el umbral de cobertura.
- No marques un escenario como omitido para que el CI pase.
