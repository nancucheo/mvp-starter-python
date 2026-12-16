---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-001 · Cada decisión vive en su archivo con formato MADR; `DECISIONS.md` es el índice; las del starter y las del producto se distinguen por prefijo

Área: Proceso · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-016 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0016-un-archivo-por-decision-con-madr.md), [ADR-001 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0001-decisiones-en-dos-niveles.md) · Relacionadas: ADR-ST-004, ADR-ST-017

## Contexto y problema

Los agentes necesitan las decisiones escritas, con su estado y sus alternativas, para no inventar razones
ni romper decisiones previas. En `sd-test` todas las decisiones empezaron en un solo archivo, que pasó de
800 líneas; se separaron en un archivo por decisión. Un proyecto creado desde este starter hereda sus
decisiones y agrega las propias: hay que distinguirlas a simple vista.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Un solo `DECISIONS.md` con todas las decisiones | Crece sin control; cada decisión nueva alarga lo que leen las personas y los agentes |
| Carpeta `doc/adr/` (adr-tools) | MADR recomienda `docs/decisions` |
| Nygard puro (estado, contexto, decisión, consecuencias) | No registra las alternativas descartadas |
| Misma numeración para starter y producto (por rangos) | No se distingue a simple vista de dónde viene una decisión |

## Resultado de la decisión

- Cada decisión vive en su archivo, en formato MADR en español: front matter (`status`, `date`,
  `decision-makers`), título, línea de metadatos, «Contexto y problema», «Opciones consideradas»,
  «Resultado de la decisión», «Consecuencias» y «Reglas para agentes (confirmación)». Plantilla:
  [`../adr-template.md`](../adr-template.md).
- **Dos prefijos:**

| Prefijo | Qué decide | Dónde |
|---|---|---|
| `ADR-ST-NNN` | El starter: proceso, herramientas, stack y arnés | `docs/decisions/starter/NNNN-….md` |
| `ADR-NNN` | El producto creado desde el starter | `docs/decisions/NNNN-….md` |

- `docs/DECISIONS.md` es el índice: enlaza cada decisión con su estado y guarda lo que no es una
  decisión (supuestos `S-NN`, pendientes, investigaciones).
- **Dos niveles:** las decisiones que afectan a más de un change, o las de producto o de negocio, van en
  `docs/decisions/`; las técnicas de un solo change, en el `design.md` de su change de OpenSpec.
  `openspec/config.yaml` lleva este reparto a cada artefacto.
- Estados: Propuesta, Aceptada, Reemplazada por ADR-…, Descartada. Una **Aceptada** obliga; una
  **Propuesta** es contexto; una **Reemplazada** es historia.

### Consecuencias

- ✅ Cada decisión tiene su historia en git y se revisa por separado.
- ✅ Se ve de inmediato si una decisión es del starter o del producto.
- ⚠️ El índice se mantiene a mano: una decisión nueva o un cambio de estado tocan dos archivos.
- ⚠️ `openspec/config.yaml` guía al agente, pero no es un chequeo: lo que no cumpla se detecta en la
  revisión.

### Reglas para agentes (confirmación)

- Antes de proponer un change, lee `docs/DECISIONS.md` y las decisiones aceptadas que toca.
- Una decisión nueva se escribe con la plantilla, con el número siguiente de su prefijo, y se agrega al
  índice en el mismo commit.
- No crees ni modifiques un `ADR-ST-NNN` desde un producto: si una decisión de producto choca con uno,
  detente y avisa.
- Al reemplazar una decisión, cambia su `status` a «Reemplazada por …» en su archivo y en el índice; no
  borres ni reescribas su contenido.
- Incluye «Chequeo contra DECISIONS.md» en todo `design.md`, con los `ADR-ST` y los `ADR` que toca.
- Si un change contradice una decisión aceptada, detente y propone una nueva que la reemplace; nunca la
  rompas en silencio.
- Pon como autor a JP y la herramienta en «asistido por»; nunca firmes como la IA.
- Cada regla vive en una sola decisión; en las demás, referénciala.
- Si cambias este reparto, actualiza también `openspec/config.yaml` en el mismo commit.
