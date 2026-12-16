import { QueryClient } from '@tanstack/react-query'

// Cliente de TanStack Query (ADR-ST-016): caché y deduplicación de los datos que vienen de la API.
// staleTime: un dato pedido hace menos de 30 s se reutiliza sin otra request; después se muestra el
// que hay y se revalida por detrás. Cada feature invalida sus claves después de una mutación.
export function crearClienteConsultas(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: { staleTime: 30_000 },
    },
  })
}
