---
name: dev-frontend-react
description: >-
  Cómo escribir el front (web/): SPA de React con Vite y TypeScript, una carpeta por feature, datos con
  TanStack Query, requests en paralelo, fechas, permisos y el estilo de docs/DESIGN-SYSTEM.md si el
  producto lo define. Úsala antes de escribir o revisar código en web/. No la uses para el backend
  (dev-backend-python) ni para decidir arquitectura nueva (eso es una decisión, ADR-ST-001).
targets: ["*"]
---

# dev-frontend-react

Reglas para escribir el front en `web/`. Las decisiones están en los ADR citados; esta skill dice cómo
aplicarlas. Si algo choca con un ADR aceptado, gana el ADR: detente y avisa.

**Contexto:** es una SPA servida como static assets del Worker (ADR-ST-007). No hay Next.js, renderizado en
servidor, React Server Components ni server actions.

## 1. Antes de escribir: documentación de la versión instalada (Context7)

No uses de memoria la API de React, Vite, TanStack Query, TypeScript o Playwright:

1. Lee la versión fijada cada vez; no la tomes de memoria ni de esta skill:
   `node -p "require('./web/package-lock.json').packages['node_modules/<paquete>'].version"`.
2. `resolve-library-id` con `libraryName` (nombre oficial: «React», «TanStack Query», «Vite») y `query`.
3. `query-docs` con el `libraryId`, una `query` de un solo tema y `version` = la del lockfile (en el
   parámetro `version`, no como sufijo del ID).
4. Si Context7 no tiene esa versión o no cubre el caso, dilo y usa, en este orden:
   1. los tipos instalados (`web/node_modules/<paquete>/**/*.d.ts`), que son de la versión exacta;
   2. el `CHANGELOG` o las notas de versión del paquete;
   3. la documentación vigente, avisando que no es la de esa versión.

   Di siempre qué fuente usaste. No inventes APIs.

## 2. Estructura (ADR-ST-012)

```
web/src/
  main.tsx                  # QueryClientProvider y App
  App.tsx                   # navegación entre features
  plataforma/               # transversal: cliente de consultas, salud, fetch y errores comunes
  features/<modulo>/
    index.ts                # API pública: lo único que importan App y las otras features
    componentes/, consultas.ts, tipos.ts …
```

- Desde fuera de una feature, importa solo su `index.ts`. oxlint lo verifica; al crear una feature,
  agrega su `override` en `web/.oxlintrc.json`.
- Un `index.ts` pequeño y propio está bien. Lo que se evita son los barrels de librerías grandes
  (importa el ícono o componente puntual).

## 3. Datos de la API: TanStack Query (ADR-ST-016)

- Lee con `useQuery`/`useQueries` y escribe con `useMutation`. Nunca `useEffect` + `fetch` para datos.
- Claves por módulo: `['<modulo>', filtro]`, `['<modulo>', id]`. Define las consultas de una feature en
  su `consultas.ts`.
- En `onSuccess` de cada mutación, invalida las claves que cambia (incluidas las de otros módulos que
  muestren el mismo dato).
- Toda request a la API pasa por un único cliente en `web/src/plataforma/api.ts`: recibe el `signal`
  de `queryFn`, envía las cookies del mismo origen y, si la respuesta es `application/problem+json` (RFC 9457, ADR-ST-010),
  lanza un error tipado con `title`, `detail`, `instance` y, en los 422, `errores` por campo. Si no
  existe, créalo en el primer change que consuma la API. Ninguna feature llama a `fetch` directamente.
- Muestra `title` y `detail`, y el `instance` como identificador para soporte.
- Tipos de la API: salen de `docs/openapi.json`, no se escriben a mano en cada feature.
  [Pendiente: la herramienta de generación de tipos se elige con el primer change que consuma la API.]
- Permisos: si la API dice qué acciones puede hacer la persona sobre un recurso, dibuja los botones solo
  desde ese dato; el front no repite reglas de permisos.

## 4. Asincronía y uso de recursos (ADR-ST-013)

- Sin cascadas: lo que no depende entre sí se pide junto (`useQueries`, varias `useQuery` en el mismo
  componente, o `Promise.all` fuera de React).
- Espera solo donde usas el dato; revisa las condiciones baratas antes de esperar una request.
- Actualizaciones no urgentes (filtrar una lista grande): `startTransition` o `useDeferredValue`.
- Cálculo pesado (más de 50 ms seguidos): un Web Worker.
- Carga diferida de pantallas pesadas con `React.lazy` y `Suspense` (el equivalente de `next/dynamic`).

## 5. Reglas de rendimiento de Vercel que aplican

Adaptadas de `vercel-labs/agent-skills`, `skills/react-best-practices` (MIT, commit `18e8440`,
revisado el 2026-12-15). Lee el archivo de una regla cuando la vayas a aplicar.

| Grupo | Reglas que aplican | Adaptación |
|---|---|---|
| Cascadas (`async-*`) | `parallel`, `defer-await`, `cheap-condition-before-await`, `dependencies` | En React, vía TanStack Query |
| Bundle (`bundle-*`) | `barrel-imports`, `dynamic-imports`, `conditional`, `preload`, `analyzable-paths` | `next/dynamic` → `React.lazy`; sin `optimizePackageImports` |
| Datos en el cliente (`client-*`) | `swr-dedup` (→ TanStack Query), `event-listeners`, `passive-event-listeners`, `localstorage-schema` | No se guardan tokens en storage |
| Re-render (`rerender-*`) | Todas | — |
| Render (`rendering-*`) | `content-visibility`, `hoist-jsx`, `conditional-render`, `usetransition-loading`, `activity`, `animate-svg-wrapper`, `svg-precision` | — |
| JavaScript (`js-*`) | Todas | — |
| Avanzadas (`advanced-*`) | Todas | — |

**No aplican:** `server-*`, `async-api-routes`, `async-suspense-boundaries` con streaming del servidor,
`bundle-defer-third-party` (no hay scripts de terceros) y `rendering-hydration-*` (no hay SSR).

## 6. Fechas, estilo y seguridad

- La API entrega UTC en ISO 8601. Muestra con `Intl.DateTimeFormat('es-CL', { timeZone:
  'America/Santiago' })`; no armes fechas con strings (ADR-ST-014).
- Estilo, densidad, colores y patrones: si existe `docs/DESIGN-SYSTEM.md`, úsalo con sus tokens; si no,
  estilos sobrios y consistentes, y avisa que falta. Textos de la interfaz en español.
- Sin `dangerouslySetInnerHTML` (oxlint `react/no-danger`). Si el producto usa una sesión con token, vive
  solo en una cookie `HttpOnly`, nunca en `localStorage` ni `sessionStorage`.

## 7. Antes de terminar

`make lint` (oxlint y `tsc`) y `make acceptance`. Toda pantalla nueva tiene su escenario en
`tests/aceptacion/<capacidad>.feature`, con las etiquetas `@CP-NN`, `@F-NN` y `@change-<nombre>`
(ADR-ST-011).

## Fuentes fijadas

| Fuente | Versión |
|---|---|
| `vercel-labs/agent-skills` · `react-best-practices` | Commit `18e8440`, revisado 2026-12-15 |
| Librerías | Las de `web/package-lock.json` |
