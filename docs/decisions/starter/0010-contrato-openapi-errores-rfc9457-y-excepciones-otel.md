---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-010 · El contrato de la API es OpenAPI 3.1; los errores siguen RFC 9457 y las excepciones se registran con OpenTelemetry

Área: Arquitectura · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-022 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0022-contrato-openapi-errores-rfc9457-y-excepciones-otel.md) · Relacionadas: ADR-ST-007, ADR-ST-009, ADR-ST-011, ADR-ST-014

## Contexto y problema

El front, las pruebas y cualquier cliente dependen de la forma de la API, y esa forma no debe cambiar sin
que se vea. Los rechazos deben distinguirse por código, no por texto, y las excepciones inesperadas deben
quedar registradas con su causa sin mostrarla al usuario. Se basa en
[RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html) y en las
[convenciones de OpenTelemetry para excepciones en logs](https://opentelemetry.io/docs/specs/semconv/exceptions/exceptions-logs/).

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| JSON Schema escrito a mano | FastAPI genera OpenAPI 3.1, que ya contiene JSON Schema 2020-12 |
| Formato de error propio | Cada cliente tendría que aprenderlo; RFC 9457 es estándar de la IETF |
| Incluir la causa o el stack en la respuesta | RFC 9457 recomienda no exponer detalles de implementación |
| Excepciones como eventos del span | Esas convenciones de OpenTelemetry quedaron deprecadas; las de logs son estables |
| SDK de OpenTelemetry dentro del Worker | Workers Logs guarda los logs sin código; el SDK suma dependencias que validar en Pyodide |

## Resultado de la decisión

**1. Contrato.** FastAPI lo genera y lo sirve en `/api/openapi.json`; se exporta a `docs/openapi.json`
(`make openapi`) y se commitea. El CI falla si difiere (`make contrato`). Los tipos del front se generan
desde ese archivo. Los modelos de entrada usan `extra="forbid"`: un campo desconocido responde 422.

**2. Errores (Problem Details).** `Content-Type: application/problem+json` con `type`, `title`, `status`,
`detail` e `instance`. Tipos base (`plataforma/errores.py`):

| `type` | HTTP | Cuándo |
|---|---|---|
| `/problemas/no-autenticado` | 401 | Sin sesión válida, cuando el producto tenga sesión |
| `/problemas/sin-permiso` | 403 | La persona no puede hacer esa acción |
| `/problemas/no-encontrado` | 404 | El recurso no existe (o el producto decide ocultarlo) |
| `/problemas/conflicto` | 409 | La acción no aplica al estado actual del recurso |
| `/problemas/datos-invalidos` | 422 | El payload no cumple el contrato; extensión `errores` con la lista de campos, sin los valores |
| `/problemas/error-interno` | 500 | Excepción inesperada; `detail` genérico |

- `instance` es un identificador opaco (`urn:ocurrencia:<id>`), el mismo que queda en el log.
- El producto puede agregar tipos más precisos; los agrega a esta tabla en una decisión propia.

**3. Excepciones.** Un manejador global escribe **una línea de log JSON** con `exception.type`,
`exception.message` y `exception.stacktrace`, más el id de la ocurrencia y el contexto permitido (ruta,
método, id del usuario), y responde 500. Los errores esperados se registran sin stack. Todo log pasa por
una lista blanca de campos. Los logs quedan en Workers Logs; exportarlos por OTLP queda para después, sin
cambiar el formato.

### Consecuencias

- ✅ El front, las pruebas y Schemathesis leen el mismo contrato.
- ✅ Con el `instance` que reporta un usuario se encuentra la causa exacta en los logs.
- ⚠️ `exception.message` puede traer datos sensibles: se sanitiza antes de escribirlo.
- ⚠️ Toda respuesta de `/api/*` lleva `X-Content-Type-Options: nosniff` y
  `Cross-Origin-Resource-Policy: same-origin` (aviso de ZAP en el spike).

### Reglas para agentes (confirmación)

- Escribe los logs con `registrar()` (`print(json.dumps(...))`); no uses `console` desde Python.
- No cambies `docs/openapi.json` a mano: regenéralo y commitéalo con el cambio que lo provoca.
- No escribas tipos de la API a mano en el front.
- Todo modelo de entrada usa `extra="forbid"`.
- Todo error responde Problem Details con un `type` de la tabla; uno nuevo se agrega primero a una
  decisión.
- Nunca incluyas el stack, la consulta SQL ni el mensaje de una excepción en una respuesta HTTP.
- No escribas en un log campos fuera de la lista blanca.
