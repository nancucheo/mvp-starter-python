---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-006 · Se fuerza `skills` 1.11.0 con un override de npm hasta que OpenSpec corrija su dependencia vulnerable de `tar`

Área: Proceso · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-024 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0024-override-de-skills-por-vulnerabilidad-de-tar.md) · Relacionadas: ADR-ST-004, ADR-ST-009

## Contexto y problema

`@fission-ai/openspec` 2.4.1 fija `skills` 1.9.1, que usa `tar` ≤ 8.0.1, con vulnerabilidades altas (por
ejemplo [GHSA-mhqm-9wj8-w7r4](https://github.com/advisories/GHSA-mhqm-9wj8-w7r4)): un archivo
comprimido malicioso puede escribir fuera de su carpeta. Es una herramienta de desarrollo, pero no se
deja abierta.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| `npm audit fix --force` | Baja OpenSpec a la 2.0.0 y se pierden los hooks de ciclo de vida y `/opsx:verify` |
| Aceptar la vulnerabilidad | Deja una vulnerabilidad alta conocida sin mitigar |
| Forzar `tar` 8.1.8 directamente | `skills` 1.9.1 declara `tar` ^7: forzar una mayor arriesga romperlo |

## Resultado de la decisión

`package.json` declara `"overrides": { "skills": "1.11.0" }` (que usa `tar` 8.1.8). Verificado el
2026-12-15 en `sd-test`: `npm audit` reporta 0 vulnerabilidades y OpenSpec 2.4.1 funciona.

### Consecuencias

- ✅ 0 vulnerabilidades en las dependencias de desarrollo, sin bajar OpenSpec.
- ⚠️ Deuda: OpenSpec corre con una versión de `skills` distinta de la que declara.
- ⚠️ El override se quita a mano cuando OpenSpec lo corrija; Dependabot avisa.

### Reglas para agentes (confirmación)

- No corras `npm audit fix --force`.
- Al actualizar `@fission-ai/openspec`, revisa `npm ls skills tar`; si ya trae `skills` ≥ 1.11.0, quita el
  override en el mismo PR.
- Después de cambiar dependencias, `npm audit` debe reportar 0 vulnerabilidades altas o críticas.
