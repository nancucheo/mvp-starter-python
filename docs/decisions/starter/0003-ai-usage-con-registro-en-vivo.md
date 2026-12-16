---
status: Aceptada
date: 2026-12-14
decision-makers: JP
---

# ADR-ST-003 · `AI-USAGE.md` responde las preguntas sobre el uso de IA y lleva un registro en vivo

Área: Proceso · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-003 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0003-ai-usage-con-registro-en-vivo.md) · Relacionadas: ADR-ST-002

## Contexto y problema

No hay un estándar para documentar cómo se usó la IA en un proyecto: `AI_POLICY.md` y `AIUSE.md` son
políticas para contribuidores, no relatos de construcción. Escrito al final y de memoria, pierde detalle y
no se puede comprobar.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Escribirlo al final, de memoria | Pierde detalle y no se puede comprobar |
| Guardar las transcripciones completas | Demasiado volumen para leer; se pueden adjuntar como anexo si se piden |

## Resultado de la decisión

`docs/AI-USAGE.md` (plantilla en el starter) tiene una sección por pregunta y una tabla de registro que se
llena durante el trabajo: hora · tarea · herramienta y modelo · delegado o asistido · dónde intervino JP ·
qué rechazó y por qué · commit. Por defecto, las preguntas son cinco: herramientas, cómo se estructuraron
el contexto y las reglas, qué se delegó completo, dónde intervino JP y por qué, y qué salida se rechazó.
Si el proyecto trae sus propias preguntas (por ejemplo, un enunciado), se usan esas.

### Consecuencias

- ✅ La sección de rechazos sale del registro, con su commit.
- ⚠️ Hay que anotar mientras se trabaja, no después.

### Reglas para agentes (confirmación)

- Al terminar una tarea, propone la fila del registro para que JP la confirme.
- Si JP rechaza o corrige una salida tuya, regístralo con el motivo.
- Lo que solo JP puede contar va como `[JP completa]`; no lo inventes.
