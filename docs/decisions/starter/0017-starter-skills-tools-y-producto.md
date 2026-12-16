---
status: Aceptada
date: 2026-12-16
decision-makers: JP
---

# ADR-ST-017 · El trabajo se reparte en tres repos: este starter, `skills-tools` y el producto; las reglas se combinan en capas y las skills de producto se instalan fijadas a un tag

Área: Proceso · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: decisiones de JP del 16-dic-2026 · Relacionadas: ADR-ST-001, ADR-ST-004, ADR-ST-009

## Contexto y problema

`sd-test` se construyó en un solo repo: el arnés, las skills de producto y el Service Desk quedaron
mezclados. De sus 31 decisiones, 14 eran del kit, 15 del producto y 2 mezclaban ambos, y las skills de
código nombraban el producto. Para empezar otro MVP sin arrastrar el anterior, hay que separar qué se
reutiliza, dónde vive y cómo se conecta.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Copiar `sd-test` y borrar lo que sobra en cada producto | Cada producto repite la limpieza y hereda decisiones que no son suyas |
| Un solo repo con starter y skills de producto | Las skills de producto no dependen del stack; se reutilizarían con otro starter |
| Skills de producto copiadas en cada repo | No hay una versión fija ni forma de actualizarlas |
| Subir `.rulesync/skills/.curated/` a git | No escala: nada comprueba que la copia coincida con `rulesync.lock` |
| Sesión incluida en el starter | Cada producto la resuelve distinto (emulada, en base de datos, con un proveedor) |
| `DESIGN-SYSTEM.md` en el starter | El estilo lo define cada producto |
| Renombrar el proyecto a mano con una checklist | Con 13 archivos y nombres que usa Cloudflare, un olvido rompe el deploy |

## Resultado de la decisión

| Repo | Qué es | Qué contiene |
|---|---|---|
| `mvp-starter-python` (este) | Plantilla de GitHub | El arnés, sus `ADR-ST-NNN`, las skills `dev-backend-python`, `dev-frontend-react` y `open-pr`, y las plantillas (ADR, INV, AI-USAGE) |
| `skills-tools` | Skills de producto, con tags | `mvp-lean-inception`, `mvp-prototype`, `mvp-to-specs` |
| El producto | Creado con «Use this template» | Su enunciado, MVP, decisiones `ADR-NNN`, sesión, estilo, specs y código |

- **Reglas en capas:** rulesync combina en un solo `CLAUDE.md` y `AGENTS.md` las reglas con `root: true`,
  por nombre de archivo. El starter trae `.rulesync/rules/10-starter.md`; el producto agrega
  `20-producto.md`, sin editar la del starter. Las reglas del método MVP (fuentes de verdad, citas a
  F-NN y O-NN) quedan en el starter, porque viven sobre todo en `openspec/config.yaml`, que es un solo
  archivo.
- **Skills de producto:** el producto declara `skills-tools` en `rulesync.jsonc` (`sources`, con el
  transporte `git` y `ref` = un tag) y corre `npx rulesync install`. El transporte `git` no usa la API
  de GitHub: no depende de un token ni de su límite de consultas (verificado en el ensayo de arranque del
  2026-12-16; el transporte `github` chocó con ese límite sin token). `.rulesync/**/.curated/` no se sube; el CI corre
  `npx rulesync install --frozen` antes de `skills:check`.
- **Decisiones del producto:** el producto crea su propia skill de registro (`decisions-record`) después de
  instalar las `mvp-*`; registra en `docs/DECISIONS.md` las «Decisiones para registrar» del MVP, citadas
  como `MVP<NN> v<N> · D-NN`. `skills-tools` no la nombra: solo exige que estén en `docs/DECISIONS.md`.
- **Renombrar:** `make renombrar NOMBRE=<nombre>` cambia el nombre del starter en todos los archivos que
  lo usan.
- **Investigaciones:** plantilla en `docs/research/plantilla-inv.md`.

### Consecuencias

- ✅ Un producto parte del arnés verificado y solo agrega lo suyo.
- ✅ Las skills de producto tienen versión y se actualizan cambiando un tag.
- ⚠️ El CI del producto depende de leer `skills-tools` en GitHub.
- ⚠️ Un cambio del starter no llega solo a los productos ya creados: una plantilla de GitHub no se
  sincroniza.

### Reglas para agentes (confirmación)

- No edites `.rulesync/rules/10-starter.md` desde un producto; agrega o cambia `20-producto.md`.
- No escribas en las skills `dev-*` nada específico de un producto; va en sus decisiones y en
  `20-producto.md`.
- No subas `.rulesync/**/.curated/`; instala con `npx rulesync install`.
- Al crear un producto, corre `make renombrar` antes del primer `make up`.
