---
name: open-pr
description: >-
  Abre un pull request en GitHub con la plantilla del repo y un título en Conventional Commits (ADR-ST-005).
  Úsala cuando JP pida abrir, crear o subir un PR de la rama actual. No mergea: el merge siempre lo hace JP.
targets: ["*"]
---

# open-pr

Abre el PR de la rama actual siguiendo ADR-ST-005. El agente abre el PR; **nunca lo mergea**.

## 1. Verificar antes de empezar

1. `gh auth status`: si `gh` no está instalado o no hay sesión, detente y pídele a JP que corra
   `gh auth login`.
2. `git branch --show-current`: si la rama es `main`, detente. Los PR salen siempre de una rama.
3. `git status --short`: si hay cambios sin commitear, pregunta a JP si los commiteas antes o si quedan
   fuera.
4. `npm run skills:check` y `npm run specs:validate` (y `make test` cuando exista) deben pasar. Si alguno
   falla, informa y no abras el PR.

## 2. Reunir el contexto

- `git log --oneline origin/main..HEAD`: los commits de la rama.
- `git diff --stat origin/main...HEAD`: los archivos que cambian.
- Los footers `Refs: ADR-NNN` y `Refs: ADR-ST-NNN` de los commits, el change de OpenSpec de la rama (si hay) y los `@CP-NN`
  que se agregaron o modificaron.

## 3. Redactar

**Título** (una línea, en Conventional Commits, igual que ADR-ST-002):

```
<tipo>(<scope opcional>): <descripción en imperativo, en español>
```

Tipos válidos: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`,
`revert`. Un cambio incompatible lleva `!` antes de los dos puntos. Si la rama tiene un solo commit, usa su
primera línea.

**Cuerpo:** lee `.github/pull_request_template.md` y completa **todas** sus secciones, en el mismo orden y
con los mismos títulos. Borra los comentarios `<!-- -->` de la plantilla.

- **Qué cambia:** de 1 a 3 frases.
- **Por qué:** el problema y por qué esta solución. Enlaza el MVP (O-NN, F-NN) o el ADR.
- **Trazabilidad:** el change, los ADR y los CP-NN. Escribe "no aplica" donde corresponda.
- **Cómo se probó:** solo los comandos que corriste y su resultado real. Lista también los checks que no
  corriste y por qué.
- **Riesgos y limitaciones:** "Ninguno" si no hay.
- **Uso de IA:** qué hizo el agente y qué revisó o decidió JP. Escribe que JP revisó, decidió o probó algo
  solo si consta en la conversación o en los commits; si no, márcalo `[Pendiente]` o pregúntale.

No inventes datos: lo que no sepas, márcalo como `[Pendiente]`.

## 4. Mostrar y confirmar

Muestra a JP el título y el cuerpo completos. Espera su confirmación antes de crear el PR, salvo que JP
haya dicho explícitamente que no hace falta.

## 5. Crear el PR

```bash
cuerpo="$(mktemp)"
cat > "$cuerpo" <<'CUERPO'
...cuerpo completo...
CUERPO
git push -u origin "$(git branch --show-current)"
gh pr create --base main --title "<título>" --body-file "$cuerpo"
```

Informa la URL del PR. Recuérdale a JP que el CI debe pasar en verde y que el merge es suyo, con
"Rebase and merge".

## Nunca

- Hacer merge (`gh pr merge`), push a `main` ni force push.
- Abrir un PR con checks locales fallando sin avisarlo en "Cómo se probó".
- Agregar pies automáticos de atribución («🤖 Generated with…», `Co-Authored-By`). El uso de IA va en la
  sección «Uso de IA» y en el footer `Assisted-by` de los commits (ADR-ST-002, ADR-ST-005).
