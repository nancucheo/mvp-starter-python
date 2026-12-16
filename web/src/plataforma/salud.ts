import { useQuery } from '@tanstack/react-query'

// Liveness de la API (ADR-ST-015). Formato application/health+json: status "pass" o "fail".
type Salud = { status: 'pass' | 'fail' }

async function consultarLivez(signal: AbortSignal): Promise<Salud> {
  const respuesta = await fetch('/api/livez', { signal })
  if (!respuesta.ok) throw new Error(`livez respondió ${respuesta.status}`)
  return (await respuesta.json()) as Salud
}

export function useSaludApi() {
  return useQuery({ queryKey: ['salud', 'livez'], queryFn: ({ signal }) => consultarLivez(signal) })
}
