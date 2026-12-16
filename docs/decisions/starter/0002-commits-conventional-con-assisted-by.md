---
status: Aceptada
date: 2026-12-14
decision-makers: JP
---

# ADR-ST-002 · Los commits siguen Conventional Commits 1.0.0 con footers `Refs` y `Assisted-by`

Área: Proceso · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-002 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0002-commits-conventional-con-assisted-by.md) · Relacionadas: ADR-ST-003, ADR-ST-005

## Contexto y problema

El uso de IA se declara, y lo declarado tiene que poder comprobarse contra el historial. Conventional
Commits modela sus footers sobre los git trailers, y el kernel de Linux define el trailer
`Assisted-by: AGENT_NAME:MODEL_VERSION`.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| `Co-Authored-By` con la IA | Presenta a la IA como coautora; la responsabilidad del commit es de JP |
| Sin trailer, declarar solo en `AI-USAGE.md` | El registro no se podría comprobar contra `git log` |
| Formato libre | Pierde el tipo (`feat`, `fix`, `test`…) que ordena y filtra el historial |

## Resultado de la decisión

Todo commit sigue Conventional Commits 1.0.0. El scope es el nombre del change de OpenSpec o del módulo.
Con asistencia de IA se agrega `Assisted-by`; si el commit implementa o cambia una decisión, `Refs` con su
id (`ADR-ST-NNN` o `ADR-NNN`, ADR-ST-001).

```
feat(registro-de-pedidos): validar la cantidad al crear un pedido

Refs: ADR-004
Assisted-by: Claude Code:claude-opus-5-5
```

### Consecuencias

- ✅ `AI-USAGE.md` se puede verificar contra `git log`.
- ✅ Cada commit queda ligado a su decisión.
- ⚠️ Disciplina extra en cada commit.

### Reglas para agentes (confirmación)

- Usa `tipo(scope): descripción` en minúsculas e imperativo; tipos: feat, fix, refactor, test, docs, chore,
  build, ci, perf, style.
- Agrega `Assisted-by: <herramienta>:<modelo>` en todo commit en que hayas participado.
- Agrega `Refs: ADR-ST-NNN` o `Refs: ADR-NNN` si el commit implementa o cambia una decisión; si la
  decisión todavía no existe, `Refs: [Pendiente]`.
- No agregues `Co-Authored-By` ni `Signed-off-by` a tu nombre.
- Un commit por responsabilidad; no mezcles feature y refactor.
