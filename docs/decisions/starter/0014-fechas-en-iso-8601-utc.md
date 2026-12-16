---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-014 · Las fechas de la API van en ISO 8601 (perfil RFC 3339), en UTC con «Z»

Área: Arquitectura · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-028 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0028-fechas-en-iso-8601-utc.md) · Relacionadas: ADR-ST-010, ADR-ST-011

## Contexto y problema

Las fechas y duraciones cruzan la API, los logs, la base y las pruebas con reloj fijo. Hay que fijar el
perfil, la zona horaria y cómo se validan, se guardan y se muestran. Se basa en
[RFC 3339](https://www.rfc-editor.org/rfc/rfc3339) y en los formatos de OpenAPI 3.1.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Fechas con la zona local (`-03:00`) | El offset cambia con el horario de verano; comparar y ordenar se complica |
| Números epoch | No se leen en los logs ni en el contrato, y no dicen la unidad |
| ISO 8601 completo, sin perfil | Permite formatos ambiguos; OpenAPI `date-time` usa RFC 3339 |

## Resultado de la decisión

| Dato | Formato | Ejemplo | En Python |
|---|---|---|---|
| Fecha y hora | RFC 3339, UTC con `Z` | `2026-12-01T12:00:00Z` | `AwareDatetime` |
| Fecha sola | `YYYY-MM-DD` | `2026-12-01` | `date` |
| Duración | ISO 8601 | `P1DT2H5M` | `timedelta` |

- Pydantic 2 serializa así y lo documenta en el OpenAPI.
- La hora se obtiene siempre del reloj inyectado (ADR-ST-011), en UTC.
- En D1 se guarda como `TEXT` en el mismo formato, que ordena bien como texto.
- Los parámetros de consulta con fechas también van en ISO 8601.
- El front recibe UTC y muestra la hora local con `Intl.DateTimeFormat('es-CL', { timeZone:
  'America/Santiago' })`.

### Consecuencias

- ✅ Un solo formato en contrato, logs, base y pruebas.
- ✅ Las fechas sin zona se rechazan con 422 antes de llegar al dominio.
- ⚠️ La conversión a hora local es responsabilidad del front.

### Reglas para agentes (confirmación)

- Tipa las fechas con `AwareDatetime`, `date` o `timedelta`; nunca `str` ni `int`.
- No formatees fechas a mano en las respuestas: deja que Pydantic las serialice.
- Guarda las fechas en D1 como `TEXT` ISO 8601 en UTC.
- Muestra las fechas en el front con `Intl.DateTimeFormat` y la zona `America/Santiago`.
