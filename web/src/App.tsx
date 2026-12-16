import { useSaludApi } from './plataforma/salud'

// Pantalla inicial del esqueleto: solo comprueba que el front llega a la API.
// Las pantallas del producto nacen de las specs de cada change, en src/features/<modulo>/ (ADR-ST-012).
export default function App() {
  const salud = useSaludApi()
  const estado = salud.isPending ? 'cargando' : salud.data?.status === 'pass' ? 'ok' : 'sin conexión'

  return (
    <main style={{ padding: 24 }}>
      <h1>MVP Starter</h1>
      <p data-testid="estado-api">API: {estado}</p>
    </main>
  )
}
