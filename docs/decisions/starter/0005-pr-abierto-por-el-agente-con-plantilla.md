---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-005 · Los PR los abre el agente con la plantilla del repo y un título en Conventional Commits; el merge es de JP

Área: Proceso · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-025 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0025-pr-abierto-por-el-agente-con-plantilla.md) · Relacionadas: ADR-ST-002, ADR-ST-003, ADR-ST-009

## Contexto y problema

Los cambios entran a `main` solo por PR. Si cada PR se redacta a mano y con un formato distinto, quien
revisa no encuentra de forma pareja qué cambió, por qué, cómo se probó y qué hizo la IA.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| PR a mano, sin plantilla | Formato disparejo; se omiten las pruebas, la trazabilidad o el uso de IA |
| `gh pr create --fill` | No incluye el por qué, cómo se probó ni el uso de IA |
| `amannn/action-semantic-pull-request` | Su configuración recomendada usa `pull_request_target`, que zizmor marca como riesgoso |
| Que el agente también mergee | Mergear es aceptar el cambio: queda en JP |

## Resultado de la decisión

| Pieza | Qué es |
|---|---|
| `.github/pull_request_template.md` | Qué cambia, por qué, trazabilidad (change, `ADR-ST`/`ADR`, CP-NN), cómo se probó, riesgos y uso de IA |
| Skill `open-pr` | Verifica los checks locales, completa la plantilla, la muestra a JP, sube la rama y abre el PR |
| `.github/workflows/pr.yml` | Valida que el título siga Conventional Commits; el título se lee como variable de entorno |
| `.claude/settings.json` → `attribution` | Sin `Co-Authored-By` ni «Generated with Claude Code»: el uso de IA ya va en la plantilla y en `Assisted-by` |
| Merge | Siempre JP, con «Rebase and merge» |

### Consecuencias

- ✅ Todos los PR tienen la misma estructura y declaran el uso de IA.
- ⚠️ El agente necesita `gh` autenticado donde corre.
- ⚠️ Con «Rebase and merge» el título del PR no se vuelve commit; los commits siguen ADR-ST-002.

### Reglas para agentes (confirmación)

- Abre los PR con la skill `open-pr`; nunca con cuerpo libre ni con `--fill`.
- Completa todas las secciones; lo que no sepas, márcalo `[Pendiente]`.
- En «Cómo se probó» escribe solo lo que corriste y su resultado real.
- Muestra el título y el cuerpo a JP antes de crear el PR.
- No agregues pies automáticos de atribución.
- Nunca mergees un PR.
