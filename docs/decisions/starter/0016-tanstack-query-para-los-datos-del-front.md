---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-016 · El front maneja los datos de la API con TanStack Query

Área: Arquitectura · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-030 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0030-tanstack-query-para-los-datos-del-front.md) · Relacionadas: ADR-ST-012, ADR-ST-013, ADR-ST-015

## Contexto y problema

Varias pantallas leen los mismos datos, y cada mutación debe reflejarse en todas. Con `useEffect` y
`fetch`, cada componente pide lo suyo, repite requests, maneja a mano «cargando» y «error», y muestra
datos viejos después de una mutación.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| SWR | Más liviana, pero sus mutaciones e invalidaciones son más básicas |
| `fetch` propio | Caché, deduplicación, reintentos e invalidación escritos a mano |

## Resultado de la decisión

- `@tanstack/react-query` 5 (versión exacta en `web/package-lock.json`), con un `QueryClient` en
  `web/src/plataforma/consultas.ts` (`staleTime` de 30 s) y `QueryClientProvider` en `main.tsx`.
- Claves de consulta por módulo: `['<modulo>', …]`. Después de una mutación se invalidan las claves que
  cambia.
- `queryFn` recibe el `signal` y lo pasa a `fetch`.
- Las consultas independientes se lanzan juntas, nunca en cascada (ADR-ST-013).

### Consecuencias

- ✅ Una request por clave aunque varios componentes la usen; estados de carga y error uniformes.
- ✅ Las pantallas se actualizan solas después de una mutación.
- ⚠️ Una dependencia más en el bundle.

### Reglas para agentes (confirmación)

- Lee los datos de la API solo con `useQuery` (o `useQueries`) y escribe con `useMutation`; no uses
  `useEffect` + `fetch` para datos.
- Invalida en `onSuccess` de cada mutación las claves que cambia.
- Pasa el `signal` de la consulta a `fetch`.
