---
status: Aceptada
date: 2026-12-14
decision-makers: JP
---

# ADR-ST-004 · Las reglas para agentes se gestionan con rulesync y el desarrollo con OpenSpec

Área: Herramientas · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-004 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0004-rulesync-y-openspec.md) · Relacionadas: ADR-ST-001, ADR-ST-006, ADR-ST-017

## Contexto y problema

Las reglas del proyecto tienen que llegar a cualquier agente (Claude Code, Codex, Antigravity u otro) sin
mantener varios archivos a mano. Los cambios de producto necesitan una estructura que se pueda revisar:
qué se pide, cómo se diseña y qué tareas se hacen.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| `CLAUDE.md` escrito a mano | Ata el proyecto a una herramienta y se duplica si se usa otra |
| `AGENTS.md` escrito a mano | Algunas herramientas no lo leen de forma nativa |

## Resultado de la decisión

- **rulesync 48.0.0** (fijado en `package.json`): reglas, skills, MCP, permisos y hooks se escriben en
  `.rulesync/` y se generan para `claudecode`, `codexcli` y `antigravity-cli` (`rulesync.jsonc`).
- **OpenSpec 2.4.1** (fijado en `package.json`): todo cambio de producto es un change: propose → apply →
  verify → archive. `openspec/config.yaml` lleva a cada artefacto las fuentes del proyecto y sus reglas.
- Siempre con `npx rulesync` y `npx openspec`, para usar la versión del proyecto.

### Consecuencias

- ✅ Una sola fuente de reglas para cualquier agente.
- ⚠️ Los archivos generados (`CLAUDE.md`, `AGENTS.md`, `.claude/`, `.agents/`, `.codex/`, `.mcp.json`)
  no se editan a mano: se pierden en la próxima generación.
- ⚠️ OpenSpec 2.4.1 no declara skills: se conectan por texto en `openspec/config.yaml`.

### Reglas para agentes (confirmación)

- No edites los archivos generados; cambia la fuente en `.rulesync/` y corre `npm run skills:generate`.
- Todo cambio de producto pasa por un change de OpenSpec antes del código.
